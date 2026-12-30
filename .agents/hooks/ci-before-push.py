#!/usr/bin/env python3
"""Block agent `git push` unless `.git/ci-passed` matches HEAD.

Wired for Claude Code (PreToolUse / Bash) and Cursor (beforeShellExecution).
Allows non-push commands, commit messages mentioning git push, malformed JSON,
and verified HEAD pushes. Blocks unstamped pushes, including chained commands
and non-HEAD refspecs.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys


def git(cwd: str, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", cwd, *args],
        capture_output=True,
        text=True,
    ).stdout.strip()


def strip_quoted(text: str) -> str:
    """Drop quoted spans so `git commit -m '…git push…'` is not a push."""
    return re.sub(r"(\"([^\"\\]|\\.)*\"|'([^'\\]|\\.)*')", '""', text)


def command_parts(command: str) -> list[str]:
    return [p.strip() for p in re.split(r"(?:&&|\|\||;|\n)", strip_quoted(command)) if p.strip()]


def is_git_push(part: str) -> bool:
    part = re.sub(r"^(?:\w+=\S*\s+)+", "", part.strip())
    match = re.search(r"(?:^|[\s;&|(])git(?:\s+-[cC]\s+(?:\"\"|\S+))*\s+push\b", " " + part)
    if not match:
        return False
    rest = (" " + part)[match.end() :]
    if re.search(r"(^|\s)(--dry-run|-n|--delete|-d)(\s|$)", rest):
        return False
    return True


def push_folder(command: str, cwd: str) -> str | None:
    if not any(is_git_push(p) for p in command_parts(command)):
        return None
    cleaned = strip_quoted(command)
    push = re.search(r"(?:^|[;&|(\n])\s*(?:\w+=\S*\s+)*git(?:\s+-[cC]\s+\S+)*\s+push\b", cleaned)
    if not push:
        push = re.search(r"\bgit(?:\s+-[cC]\s+\S+)*\s+push\b", cleaned)
    if not push:
        return None
    folder = cwd
    path = r"(\"[^\"]*\"|'[^']*'|[^\s;&|]+)"
    for move in re.findall(r"(?:^|[;&|(\n])\s*cd\s+" + path, cleaned[: push.start()]):
        folder = os.path.join(folder, os.path.expandvars(os.path.expanduser(move.strip("\"'"))))
    for move in re.findall(r"\s-C\s+" + path, push.group(0)):
        folder = os.path.join(folder, os.path.expandvars(os.path.expanduser(move.strip("\"'"))))
    return folder


def tokens_after_push(part: str) -> list[str]:
    try:
        words = shlex.split(part, posix=True)
    except ValueError:
        words = part.split()
    while words and re.match(r"^\w+=\S*$", words[0]):
        words = words[1:]
    i = 0
    while i < len(words):
        base = words[i].rsplit("/", 1)[-1]
        if base == "git":
            i += 1
            while i < len(words) and words[i] in ("-c", "-C"):
                i += 2
            if i < len(words) and words[i] == "push":
                i += 1
                break
        i += 1
    else:
        return []
    out: list[str] = []
    while i < len(words):
        w = words[i]
        if w.startswith("-") and not w.startswith("--"):
            # short flags; none of the common ones take a separate refspec value we care about
            i += 1
            continue
        if w.startswith("--"):
            if w in ("--repo", "--receive-pack", "--exec", "--push-option") or w in ("-o",):
                i += 2
                continue
            if "=" in w or w in ("--all", "--mirror", "--tags", "--follow-tags", "--atomic", "--prune"):
                i += 1
                continue
            i += 1
            continue
        out.append(w)
        i += 1
    return out


def is_non_head_ref_push(part: str, repo: str) -> bool:
    head = git(repo, "rev-parse", "HEAD")
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    args = tokens_after_push(part)
    if not args:
        return False
    refspecs = args
    first = args[0]
    if ":" not in first and first not in ("HEAD", branch) and not first.startswith("refs/") and not re.fullmatch(
        r"[0-9a-f]{7,40}", first
    ):
        refspecs = args[1:]
    if not refspecs:
        return False
    for spec in refspecs:
        src = spec.split(":", 1)[0]
        if src in ("", "HEAD", branch):
            continue
        resolved = git(repo, "rev-parse", f"{src}^{{commit}}")
        if not resolved or resolved != head:
            return True
    return False


def stamp_path(repo: str) -> str:
    common = git(repo, "rev-parse", "--git-common-dir")
    if not os.path.isabs(common):
        common = os.path.join(repo, common)
    return os.path.join(os.path.realpath(common), "ci-passed")


def decide(payload: dict) -> tuple[bool, str]:
    command = payload.get("command") or (payload.get("tool_input") or {}).get("command") or ""
    if isinstance(command, list):
        command = " ".join(str(c) for c in command)
    cwd = payload.get("cwd") or os.getcwd()
    folder = push_folder(command, cwd)
    if folder is None:
        return True, ""
    root = git(folder, "rev-parse", "--show-toplevel")
    if not root:
        return False, (
            "Could not resolve the git checkout for this push. "
            "Run `make ci` then `git push` from the repository root."
        )
    for part in command_parts(command):
        if is_git_push(part) and is_non_head_ref_push(part, root):
            return False, "Blocked: push refspec is not the current HEAD. Push HEAD only after `make ci`."
    head = git(root, "rev-parse", "HEAD")
    stamp = stamp_path(root)
    if os.path.isfile(stamp) and open(stamp, encoding="utf-8").read().strip() == head:
        return True, ""
    return False, (
        "Blocked git push: `.git/ci-passed` does not match HEAD. "
        "Run `make ci` from the repo root, then push."
    )


def is_cursor_payload(payload: dict) -> bool:
    if "cursor_version" in payload:
        return True
    if payload.get("hook_event_name") == "beforeShellExecution":
        return True
    if "tool_input" in payload:
        return False
    return "command" in payload


def main() -> int:
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            payload = {}
    except json.JSONDecodeError:
        # Malformed JSON: allow
        return 0

    ok, msg = decide(payload)
    cursor = is_cursor_payload(payload)
    if ok:
        if cursor:
            print(json.dumps({"permission": "allow"}))
        return 0
    if cursor:
        print(json.dumps({"permission": "deny", "user_message": msg, "agent_message": msg}))
        return 0
    print(msg, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
