# News

This file gives a short, release-oriented view of what changed between versions.

## v1.2.3 - 2026-07-27

- Prevented Git-generated verbose diffs from being validated as commit body
  text while preserving validation of ordinary scissors-marker content.

## v1.2.2 - 2026-05-23

- Improved the README structure with a branded HTML header, quick start,
  command reference, shorter project structure, and license section.
- Removed misleading git-tools template title/footer comments from the commit
  message template.

## v1.2.1 - 2026-05-17

- Added project branding assets and a transparent logo to the README.

## v1.2.0 - 2026-05-14

- Suppressed the Gitleaks ASCII banner while keeping scan logs visible.
- Added compact version stamps to copied hooks and gitmessage files.
- Documented full repository Gitleaks scans for release and import audits.

## v1.1.0 - 2026-05-12

- Added `--repo PATH` for local installs and uninstalls targeting another repo.
- Added Forgejo Actions CI for release verification.
- Added installable `git-commit-guidance` skill for agent commit workflows.
- Upgraded legacy unmarked git-tools Gitleaks hooks during copied installs.
- Clarified install examples by showing `--install` explicitly.

## v1.0.0 - 2026-05-10

Initial release of `git-tools`.

- Added reusable `pre-commit` and `commit-msg` hooks.
- Added split install command for hooks and gitmessage in linked or copied mode.
- Added commit message template and validator rules.
- Added Makefile targets and test scripts for local verification.
- Added documentation for installing, testing, and adding validator fixtures.
