# Local CI gates for yjkong.com. Agents: run `make ci` before `git push`.
SHELL := /bin/bash
.PHONY: check ci

# Fail closed if production output is missing/empty, or if tests ran zero cases.
check:
	@set -euo pipefail; \
	echo "check: tests"; \
	CI=true npm test -- --watchAll=false --coverage=false 2>&1 | tee /tmp/my-website-test.log; \
	if ! grep -Eq 'Tests:[[:space:]]+.*[1-9][0-9]*[[:space:]]+total' /tmp/my-website-test.log; then \
		echo "check: zero-work guard — no tests ran" >&2; \
		exit 1; \
	fi; \
	echo "check: production build"; \
	npm run build; \
	if [ ! -s build/index.html ]; then \
		echo "check: zero-work guard — build/index.html missing or empty" >&2; \
		exit 1; \
	fi; \
	js=$$(find build/static/js -type f -name '*.js' 2>/dev/null | head -n 1); \
	css=$$(find build/static/css -type f -name '*.css' 2>/dev/null | head -n 1); \
	if [ -z "$$js" ] || [ ! -s "$$js" ]; then \
		echo "check: zero-work guard — JS bundle missing or empty" >&2; \
		exit 1; \
	fi; \
	if [ -z "$$css" ] || [ ! -s "$$css" ]; then \
		echo "check: zero-work guard — CSS bundle missing or empty" >&2; \
		exit 1; \
	fi; \
	echo "check: ok ($$js, $$css)"

# Exact-SHA clean-worktree gate. Stamp lives in the common git dir as ci-passed.
ci:
	@set -euo pipefail; \
	unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX || true; \
	root=$$(pwd); \
	head=$$(git rev-parse HEAD); \
	common=$$(cd "$$(git rev-parse --git-common-dir)" && pwd); \
	stamp="$$common/ci-passed"; \
	if [ -f "$$stamp" ] && [ "$$(tr -d '[:space:]' < "$$stamp")" = "$$head" ]; then \
		echo "ci: skip — already passed for $$head"; \
		exit 0; \
	fi; \
	tmp=$$(mktemp -d "$${TMPDIR:-/tmp}/my-website-ci.XXXXXX"); \
	cleanup() { git -C "$$root" worktree remove --force "$$tmp/repo" 2>/dev/null || true; rm -rf "$$tmp"; }; \
	trap cleanup EXIT; \
	trap 'exit 130' INT TERM; \
	echo "ci: worktree at $$head"; \
	git worktree add --detach "$$tmp/repo" "$$head"; \
	cd "$$tmp/repo"; \
	npm ci; \
	$(MAKE) check; \
	printf '%s\n' "$$head" > "$$stamp"; \
	echo "ci: passed for $$head"
