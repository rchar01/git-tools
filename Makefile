SHELL := /bin/sh
.DEFAULT_GOAL := help

GIT_TOOLS ?= bin/git-tools
DOCTOR ?= bin/doctor
TEST_COMMIT_MSG ?= bin/test-commit-msg
TEST_SMOKE ?= bin/test-smoke
TEST_UPDATE ?= tests/test_update.py

.PHONY: help check-tools bootstrap lint test test-commit-msg smoke-test test-update verify clean

## Show available commands
help:
	@printf '%s\n' 'Available targets:'
	@awk '\
		/^## / { help = substr($$0, 4); next } \
		/^[a-zA-Z0-9_.-]+:/ { \
			if (help != "") { \
				target = $$1; \
				sub(/:.*/, "", target); \
				printf "  %-24s %s\n", target, help; \
				help = ""; \
			} \
		} \
	' $(MAKEFILE_LIST) | sort

## Check required tools
check-tools:
	@command -v git >/dev/null 2>&1 || { echo "git not found" >&2; exit 1; }
	@command -v python3 >/dev/null 2>&1 || { echo "python3 not found" >&2; exit 1; }

## Install local hooks and .gitmessage, run diagnostics, and verify
bootstrap: check-tools
	@"$(GIT_TOOLS)" --install --hooks --gitmessage --local --copy
	@"$(DOCTOR)"
	@$(MAKE) verify

## Check shell script syntax
lint:
	@sh -n bin/git-tools
	@sh -n bin/install-hooks
	@sh -n bin/uninstall-hooks
	@sh -n bin/doctor
	@sh -n bin/test-commit-msg
	@sh -n bin/test-smoke
	@sh -n lib/git_tools/render-copy
	@sh -n hooks/pre-commit
	@sh -n hooks/commit-msg

## Run all tests
test: test-commit-msg

## Run commit message validator fixtures
test-commit-msg: check-tools
	@$(TEST_COMMIT_MSG)

## Smoke test split install and uninstall flows
smoke-test: check-tools
	@$(TEST_SMOKE)

## Check update previews, installs and commits in temporary repositories
test-update: check-tools
	@python3 -B "$(TEST_UPDATE)"

## Run all checks used before committing
verify: lint test smoke-test test-update

## Explain automatic smoke-test cleanup
clean:
	@printf '%s\n' 'Each smoke test removes its own temporary directory on exit.'
