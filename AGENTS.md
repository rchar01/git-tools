# AGENTS.md

## Agent Toolbox

Use available specialist tools or subagents when relevant for:

- Codebase exploration and understanding unfamiliar code.
- Code review, regression checks and identifying missing tests.
- Running tests, builds, linting and summarizing failures.
- External research and upstream documentation verification.
- Dependency selection, version compatibility and migrations.
- Security and privacy reviews.
- Drafting commit messages from staged changes.

## Repo Map

- `bin/git-tools` is the main install/uninstall CLI; `bin/install-hooks` and `bin/uninstall-hooks` are compatibility wrappers.
- `hooks/pre-commit` and `hooks/commit-msg` are source hooks for linked installs and copy installs.
- `config/gitleaks.toml` is optional and must retain the built-in Gitleaks rules via `[extend]` and `useDefault = true`.
- `lib/git_tools/commit_msg_check.py` owns commit message validation rules.
- `templates/gitmessage` is copied to repo `.gitmessage` by `--gitmessage --local --copy`.
- `bin/test-commit-msg` and `bin/test-smoke` contain test logic; the `Makefile` is intentionally a thin task runner.

## Commands

- Set up this checkout with `make bootstrap` when requested. It installs local copies of the hooks and tracked `.gitmessage`, runs `bin/doctor`, then runs `make verify`.
- Run all checks locally before handoff: `make verify`.
- Run commit message fixture tests: `make test` or `bin/test-commit-msg`.
- Run installer smoke test: `make smoke-test` or `bin/test-smoke`.
- Isolate smoke tests from inherited Git configuration and repository variables. Clean up only the directory allocated by `mktemp -d` for that run. Keep `make clean` informational.
- Check shell syntax only: `make lint`.
- Show available Make targets: `make help`.

## Installer Behavior To Preserve

- `bin/git-tools` requires explicit targets: `--hooks`, `--gitmessage`, or both.
- `--install` is the default action, but user-facing install examples should include it explicitly.
- Linked mode is default and configures Git to point at this checkout.
- Linked uninstall removes only exact matches for this checkout in the selected scope. Ignore missing matches and propagate Git configuration errors.
- `--repo PATH` is supported for local installs and uninstalls targeting another Git repository. Reject empty paths and preserve argument boundaries in both wrappers.
- Copy mode requires `--local --copy`. Use the common Git directory's `hooks/` for install, uninstall, and diagnostics. Warn about shared hooks when targeting a linked worktree.
- Copy mode must not change `core.hooksPath`; warn if the effective setting, including inherited configuration, may redirect Git.
- Copied gitmessage installs with `git config --local commit.template .gitmessage`.
- Copied template uninstall requires a managed or missing path and an exact local `commit.template` match (`.gitmessage` or its absolute path). Remove matching duplicates before deleting any selected files. Propagate Git errors.
- Warn on template install if Git's configured comment prefix can leave `#` instructions in the message. Preserve the user's Git comment settings.
- Before copying either target, check any requested `.gitmessage`. Refuse symlinks, non-regular files, and unmanaged templates. Preserve upgrades of older managed templates.
- Only regular files with a complete `git-tools` install comment are managed. Copy install must refuse other existing destinations, and uninstall must preserve them.
- Copy install may also replace the exact two-line unmarked git-tools `pre-commit` hook that only runs the default Gitleaks command.
- Copied `commit-msg` hooks call the validator from this checkout, so moving the checkout requires reinstalling.

## Commit Message Fixtures

- Reject the bundled template header with a conflicting or unresolved `auto` prefix. Preserve ordinary `#` lines under explicit non-`#` prefixes. Exclude verbose diffs before checking for the header.
- Optional `Signed-off-by:` trailers must not satisfy the body requirement or hide a `BREAKING CHANGE:` footer, even in a separate trailing paragraph.
- The validator must ignore Git-generated verbose sections beginning at the
  exact scissors marker while continuing to validate ordinary message content
  that contains the same marker.
- Valid commit messages go in `tests/commit-msg/valid/*.txt`.
- Invalid commit messages go in `tests/commit-msg/invalid/*.txt`. Register each expected error prefix in `bin/test-commit-msg`. Negative cases require exit status 1 and the intended validation error.
- Configured-prefix fixtures go in `tests/commit-msg/configured/*.txt` and are
  run explicitly with isolated Git configuration by `bin/test-commit-msg`.
- Fixtures are full commit messages, not just subjects.
- After changing validator rules or fixtures, run `make test` and usually `make verify`.

## Documentation Coupling

- Update `README.md` when install flags, hook behavior, Make targets, or test workflows change.
- Update `NEWS.md` and `CHANGELOG.md` for release-visible changes.
- Refresh the repo-local `.gitmessage` after template edits by running `bin/git-tools --install --gitmessage --local --copy`.
