---
name: testing
description: How to verify yjkong.com changes — Makefile gates, zero-work fail-closed, and what counts as proof.
---

# Testing

Verification is the product. Plausible explanations are not proof.

## Gates

- **`make check`** — runs the repo tests (fail closed if zero tests run) and a production `npm run build`, then asserts `build/index.html` and non-empty JS/CSS bundles exist.
- **`make ci`** — clean `git worktree` at `HEAD`, fresh `npm ci`, then `make check`. On success writes `HEAD` to `.git/ci-passed`. Skips if that stamp already matches `HEAD`. Always removes the temp worktree.
- **Push** — `.agents/hooks/ci-before-push.py` blocks agent `git push` unless `.git/ci-passed` equals `HEAD`. Run `make ci` first.

## Judgment

- Never delete, skip, or weaken tests to go green.
- Prefer failing closed on missing artifacts over assuming the build worked.
- Report real command output for check/ci, not summaries.
- Visual or copy changes still need the same gates; they do not replace them.
