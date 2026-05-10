# News

This file gives a short, release-oriented view of what changed between versions.

## v1.0.0 - 2026-05-10

Initial release of `git-tools`.

- Added reusable `pre-commit` and `commit-msg` hooks.
- Added split install command for hooks and gitmessage in linked or copied mode.
- Added `--repo PATH` for local installs and uninstalls targeting another repo.
- Added commit message template and validator rules.
- Added Makefile targets and test scripts for local verification.
- Added Forgejo Actions CI for release verification.
- Added installable `git-commit-guidance` skill for agent commit workflows.
- Added documentation for installing, testing, and adding validator fixtures.
- Upgraded legacy unmarked git-tools Gitleaks hooks during copied installs.
