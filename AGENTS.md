# Agent notes — yjkong.com

Personal site for Yejin Kong. Prefer small, accurate edits over redesigns.

## Skills

Durable judgment lives in `.agents/skills/` (symlinked for Claude Code under `.claude/skills/`):

- `project-goals` — what done means for this site
- `design-principles` — editorial look, voice, Storypipe leave-alone
- `testing` — how to prove a change

## Gates

- `make check` — tests (fail if zero run) + production `npm run build`, then assert non-empty `build/index.html` and JS/CSS bundles
- `make ci` — clean worktree at `HEAD`, `npm ci`, `make check`, stamp `.git/ci-passed`; skips when the stamp already matches `HEAD`
- `.agents/hooks/ci-before-push.py` — blocks agent `git push` unless that stamp matches `HEAD` (Claude `PreToolUse` + Cursor `beforeShellExecution`)

Do not touch `src/` or `public/` unless the task needs a visible change. Leave any reserved Storypipe homepage slot alone until asked.
