# Changelog

All notable changes to `git-tools` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
and adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.3] - 2026-07-27

### Fixed

- Prevented the commit message validator from treating Git-generated verbose
  diffs as body text while continuing to validate ordinary message content
  containing the scissors marker.

## [1.2.2] - 2026-05-23

### Changed

- Improved the README structure with a branded HTML header, quick start,
  command reference, shorter project structure, and license section.
- Removed misleading git-tools template title/footer comments from the commit
  message template.

## [1.2.1] - 2026-05-17

### Added

- Added project branding assets under `assets/brand/`.
- Added the transparent project logo to the README header.

## [1.2.0] - 2026-05-14

### Added

- Added compact version stamps to copied hooks and gitmessage files.
- Added README guidance for running full repository Gitleaks scans before
  releases or after importing commits.

### Changed

- The Gitleaks pre-commit hook now uses `--no-banner` while keeping verbose scan
  logs visible.

## [1.1.0] - 2026-05-12

### Added

- Added `--repo PATH` for local installs and uninstalls targeting another Git
  repository without changing directories.
- Added installable `git-commit-guidance` skill and install/uninstall scripts
  for agent commit workflows.
- Added Forgejo Actions CI to run `make verify`.

### Changed

- Copy install mode upgrades the legacy unmarked git-tools Gitleaks
  `pre-commit` hook.
- User-facing install examples and CLI help now include `--install` explicitly,
  even though install remains the default action.

## [1.0.0] - 2026-05-10

### Added

- Added `bin/git-tools` as the main install/uninstall command with explicit
  `--hooks` and `--gitmessage` targets.
- Added linked install mode for global or local Git configuration.
- Added copied local install mode for writing hooks to `.git/hooks` and
  `.gitmessage` to the target repository.
- Added compatibility wrappers: `bin/install-hooks` and `bin/uninstall-hooks`.
- Added `pre-commit` hook for staged Gitleaks scans.
- Added `commit-msg` hook backed by the Python commit message validator.
- Added commit message template in `templates/gitmessage`.
- Added `bin/doctor` for checking local tool and Git configuration status.
- Added `bin/test-commit-msg` and commit-message validator fixtures.
- Added `bin/test-smoke` for copied install/uninstall smoke testing.
- Added `Makefile` targets for help, lint, tests, smoke tests, verification,
  and cleanup.
- Added README documentation for installation modes, commit message rules,
  testing, and adding fixtures.

### Changed

- Copy install mode leaves `core.hooksPath` unchanged and warns when copied
  `.git/hooks` files may not run because a custom hooks path is configured.
- Copied gitmessage installs with `git config --local commit.template
  .gitmessage`.
- Commit message validation ignores leading and trailing blank lines to match
  Git cleanup behavior around editor/template padding.

### Fixed

- Prevented copy installs from overwriting existing unmanaged project hooks.
- Ensured copied `commit-msg` hooks can still find the validator in the
  `git-tools` checkout.
- Made smoke tests use a process-specific temporary repository to avoid
  parallel test collisions.
- Avoided changing source file modes during uninstall flows.
