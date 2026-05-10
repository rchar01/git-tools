SHELL := /bin/sh
.DEFAULT_GOAL := help

GIT_TOOLS ?= bin/git-tools
TEST_COMMIT_MSG ?= bin/test-commit-msg
TEST_SMOKE ?= bin/test-smoke

.PHONY: help check-tools install-skill uninstall-skill lint test test-commit-msg smoke-test verify clean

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

## Install the git-commit-guidance skill into ~/.agents/skills
install-skill:
	@./scripts/install-skill

## Remove the git-commit-guidance skill from ~/.agents/skills
uninstall-skill:
	@./scripts/uninstall-skill

## Check shell script syntax
lint:
	@sh -n bin/git-tools
	@sh -n bin/install-hooks
	@sh -n bin/uninstall-hooks
	@sh -n bin/doctor
	@sh -n bin/test-commit-msg
	@sh -n bin/test-smoke
	@sh -n hooks/pre-commit
	@sh -n hooks/commit-msg
	@sh -n scripts/install-skill
	@sh -n scripts/uninstall-skill

## Run all tests
test: test-commit-msg

## Run commit message validator fixtures
test-commit-msg: check-tools
	@$(TEST_COMMIT_MSG)

## Smoke test split install and uninstall flows
smoke-test: check-tools
	@$(TEST_SMOKE)

## Run all checks used before committing
verify: lint test smoke-test

## Remove temporary test outputs
clean:
	@rm -rf "$${TMPDIR:-/tmp}"/git-tools-smoke-test-*
	@rm -rf "$${TMPDIR:-/tmp}"/git-tools-skills-test-*
