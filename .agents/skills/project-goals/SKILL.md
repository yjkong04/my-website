---
name: project-goals
description: Success criteria for yjkong.com — keep the personal site accurate, fast, and shippable without redesigning it.
---

# Project goals

This repo is Yejin's personal site at **yjkong.com**: name, bio, links, and project cards. Agents maintain it; they do not reinvent it.

## Done means

- Bio, now, and project facts stay true to what Yejin wrote. Prefer small copy fixes over rewrites.
- Production build succeeds (`make check` / `make ci`). A green stamp in `.git/ci-passed` matching `HEAD` is required before `git push`.
- No drive-by redesign: layout, type, color, and card treatment stay as they are unless she asks.
- Storypipe stays where it is (project card + `/storypipe/`). Do not wire a new homepage embed or uncomment a reserved slot until she asks.

## Guardrails

- Prefer evidence over claims: run the Makefile gates; do not invent pass results.
- Prefer the smallest diff that keeps the site honest and building.
- If a request trades accuracy or shippability for novelty, choose accuracy and ask.
