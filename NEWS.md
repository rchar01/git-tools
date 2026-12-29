# News

This file gives a short, release-oriented view of what changed between versions.

## v2.1.1 - 2026-12-29

- `git-tools-update` now flags copied installs for `REVIEW` before the
  first commit or when `commit.template` points to a missing `.gitmessage`.
  `--apply` skips these repositories with or without `--commit`.
  Hooks-only installs still work without a template.

## v2.1.0 - 2026-12-29

- Run `bin/git-tools-update ~/Projects` to preview updates to copied hooks
  and templates across your repositories. The report groups projects by
  branch, target and installed version. Use `--verbose` for the full list.
- Use `--apply` to confirm and refresh eligible copies. The updater skips
  repositories with staged or unstaged changes. Add `--commit` to create
  local commits for changed, tracked `.gitmessage` files. Nothing is pushed.
  See [Update Copies Across Projects](README.md#update-copies-across-projects).
- The updater skips files that differ only in their version comments.
  Use `--refresh-version` to include them in the batch.

## v2.0.1 - 2026-12-29

- You can now start commit subjects with `Allow` or `Discard`.

## v2.0.0 - 2026-12-25

### Upgrading from 1.x

- `make install-skill`, `make uninstall-skill`, and the standalone skill
  scripts have been removed. Manage `git-commit-guidance` through
  `ai-skill-definitions`. Existing copies still work. Before installing the
  catalog, move any copy installed by `git-tools` outside the target directory
  as a backup.
- Linked uninstall and copied template uninstall now require Git 2.30+.
  Both remove only matching settings and report Git configuration errors.
  Copied template uninstall also removes duplicate matches and leaves files
  in place if a configuration change fails.

### Hooks and installation

- Copy installs preserve custom `.gitmessage` files and symlinks. If the
  template conflicts, the installer stops before copying hooks.
- Copy installs and uninstalls preserve symlinked hooks and custom files
  that merely mention `git-tools`. Legacy hook upgrades require an exact match.
- Copied hooks now use Git's shared hooks directory in linked worktrees.
  The installer also warns about inherited `core.hooksPath` settings.
- The CLI rejects empty `--repo` paths. Both wrappers preserve quoted paths,
  and copied hooks work when the `git-tools` path contains an apostrophe.
- Template installs warn when Git may keep the `#` instructions. The commit
  hook rejects the template header if Git's prefix differs or is unknown.
- Git sign-offs are optional footers. They no longer count as the required
  body or interfere with breaking-change checks.
- Selecting the bundled `config/gitleaks.toml` now keeps Gitleaks' built-in
  rules enabled.

### Local development

- Run `make bootstrap` in a `git-tools` checkout to install its hooks and
  template locally, show diagnostics, and run all checks.
- Run `make verify` locally. Forgejo Actions no longer runs checks on pushes
  or pull requests.
- `make test` checks why each invalid message failed and reports missing
  fixtures and unexpected validator output.
- Smoke tests isolate Git settings and clean up their own temporary
  directories. `make clean` now explains cleanup without deleting files.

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
