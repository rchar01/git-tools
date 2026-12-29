# Changelog

All notable changes to `git-tools` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
and adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.1.1] - 2026-12-29

### Fixed

- Fixed `git-tools-update` reporting `CURRENT` for copied installs before
  the first commit. When `commit.template` points to a missing `.gitmessage`,
  the updater now reports `REVIEW` and skips hook updates.

## [2.1.0] - 2026-12-29

### Added

- Added `bin/git-tools-update` to preview updates to copied hooks and
  templates by branch, target and installed version. `--verbose` shows
  the full inventory.
- Added `--apply` to confirm and recheck each batch, `--commit` to commit
  tracked template changes locally, and `--refresh-version` to include
  changes to version comments alone.
- Added `make test-update` to `make verify` for isolated updater tests.

### Fixed

- Copy installs now prepare all selected files before writing them, preserve
  source permissions and handle worktree names ending in newlines.

## [2.0.1] - 2026-12-29

### Changed

- Added `Allow` and `Discard` to the list of accepted verbs in the
  `commit-msg` validator and commit message template.

## [2.0.0] - 2026-12-25

### Changed

- Moved the `git-commit-guidance` skill to the `ai-skill-definitions` catalog.
  Move any copy installed by `git-tools` outside the target directory before
  installing the catalog to preserve local edits.
- Raised the Git requirement to 2.30 for linked uninstall and copied template
  uninstall. Both use `git config --fixed-value` to match settings exactly.

### Removed

- Removed `make install-skill`, `make uninstall-skill`, and the standalone
  skill installers.
- Removed the Forgejo Actions workflow. All checks remain available locally
  through `make verify`.

### Added

- Added `make bootstrap` to install local copies of the hooks and commit
  template, run `bin/doctor`, and run `make verify` in order.

### Fixed

- Checked the expected validation error for each negative fixture and
  reported missing files, unregistered cases, and unexpected errors.
- Removed all matching local `commit.template` entries before deleting copied
  files. Copied template uninstall now stops on Git configuration errors.
- Isolated smoke-test repositories and Git configuration in a private
  temporary directory per run. Removed wildcard deletion from `make clean`.
- Warned about conflicting Git comment prefixes on template installation.
  Rejected leftover `git-tools` template headers while preserving ordinary
  `#` lines under custom prefixes.
- Recognized `Signed-off-by:` trailers and validated consecutive footer
  paragraphs together, including sign-offs separated by a blank line.
- Required a complete install comment on regular files for copy management.
  Legacy hook detection now compares the entire file, including its last line.
- Used Git's common hooks directory for copy installs, uninstalls, and
  diagnostics in linked worktrees. Checked the effective `core.hooksPath`
  when warning about redirected hooks.
- Rejected missing or empty `--repo` paths and preserved spaces and wildcard
  characters in paths passed through the compatibility wrappers.
- Quoted the validator path in copied `commit-msg` hooks for checkouts with
  apostrophes in their names.
- Limited linked uninstall to exact matches for this checkout and reported
  errors when Git cannot write the configuration.
- Enabled the built-in Gitleaks rules in the optional `config/gitleaks.toml`.
- Checked `.gitmessage` before copying hooks or changing Git settings. Refused
  unmanaged templates, symlinks, and non-regular files.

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
