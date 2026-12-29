<div align="center">
  <img src="assets/brand/git-tools-forge-avatar-transparent-512.png" width="256" alt="git-tools logo">
</div>

<h1 align="center">git-tools</h1>

<p align="center">
  Personal Git hooks and workflow tools for safer, cleaner commits.
</p>

---

## Overview

`git-tools` is a small CLI and hook collection for installing reusable Git
workflow guardrails. It provides a Gitleaks `pre-commit` hook, a Python-backed
`commit-msg` validator, a commit message template, and installer smoke tests.

Use it when you want the same commit hygiene checks across personal projects or
when you need to copy managed hooks into a repository's `.git/hooks` directory.

## Features

- Scan staged changes for leaked secrets with Gitleaks before commits.
- Enforce structured commit messages with a `commit-msg` hook.
- Provide a reusable commit message template.
- Install hooks and gitmessage globally, locally, or by copying into a repo.
- Target another repository with `--repo PATH` for local installs.
- Preview and refresh copied files across a directory of repositories.
- Run local diagnostics, fixture tests, and installer smoke tests.

## Requirements

- Git (2.30+ for linked uninstall and copied template uninstall;
  2.45+ for `core.commentString`)
- POSIX-compatible shell
- Python 3.10+
- Gitleaks, required for the `pre-commit` hook. Install it from
  <https://github.com/gitleaks/gitleaks>.

## Quick Start

Clone the repository somewhere stable:

```sh
git clone https://codeberg.org/rch/git-tools.git ~/.local/share/git-tools
```

Install hooks and the gitmessage template globally by linked configuration:

```sh
~/.local/share/git-tools/bin/git-tools --install --hooks --gitmessage --global
```

Check the installation:

```sh
~/.local/share/git-tools/bin/doctor
```

Linked install is the default. Git points at files in this checkout, so future
updates to `git-tools` apply without reinstalling.

## Bootstrap This Checkout

To work on `git-tools` itself, run this from the root of your clone:

```sh
make bootstrap
```

This runs `bin/git-tools --install --hooks --gitmessage --local --copy`,
then `bin/doctor`, then `make verify`. It sets the local `commit.template`
to `.gitmessage` and leaves `core.hooksPath` unchanged. Check the diagnostics
for an existing hooks path that may redirect Git.

Run it again to refresh the copies after an update. The version stamp in
the tracked `.gitmessage` can change, so review `git diff -- .gitmessage`
before staging. For routine checks without reinstalling, use `make verify`.

## Command Reference

```sh
git-tools [--install|--uninstall] [--hooks] [--gitmessage] [--global|--local] [--copy] [--repo PATH]
```

| Option | Description |
| --- | --- |
| `--install` | Install selected targets. This is the default, but examples show it explicitly. |
| `--uninstall` | Remove selected targets. |
| `--hooks` | Install or uninstall Git hooks. |
| `--gitmessage` | Install or uninstall the commit message template. |
| `--global` | Use global Git config. This is the default scope. |
| `--local` | Use local Git config for the current repository. |
| `--copy` | Copy files into the local repository. Requires `--local`. |
| `--repo PATH` | Target another local Git repository. Requires `--local` and a non-empty path. |

Choose at least one target: `--hooks`, `--gitmessage`, or both.

## Installation Modes

The bundled template uses `#` for comments. If you set `core.commentChar`
or `core.commentString` to another prefix or `auto`, Git may keep the
instructions in the commit. Template installs warn without changing these
settings. Global installs check global configuration; local installs check
the target repository's effective configuration.

Git versions before 2.45 ignore `core.commentString`, while `git-tools`
uses the last configured value of either comment setting. With older Git,
use only `core.commentChar` and choose a single ASCII character.

If `commit-msg` detects the bundled header with a different comment prefix,
remove the template instructions from the message and retry. This also
applies when `auto` is set and the hook cannot tell which prefix Git chose.
Ordinary `#` lines still count as text with an explicit non-`#` prefix. To
keep a custom prefix, install only `--hooks` and use a matching template.

### Linked Install

Linked install configures Git to use hooks and templates directly from this
`git-tools` checkout.

Install hooks and gitmessage globally for all repositories:

```sh
~/.local/share/git-tools/bin/git-tools --install --hooks --gitmessage --global
```

Install hooks and gitmessage for one repository only:

```sh
cd /path/to/project
~/.local/share/git-tools/bin/git-tools --install --hooks --gitmessage --local
```

Install hooks and gitmessage for another repository without changing
directories:

```sh
~/.local/share/git-tools/bin/git-tools --install --hooks --gitmessage --local --repo /path/to/project
```

Install only hooks:

```sh
~/.local/share/git-tools/bin/git-tools --install --hooks --local
```

Install only gitmessage:

```sh
~/.local/share/git-tools/bin/git-tools --install --gitmessage --local
```

### Copied Local Install

Copied install writes selected files into the target repository. Hooks are
copied to `.git/hooks/`; gitmessage is copied to `.gitmessage` and configured
with `git config --local commit.template .gitmessage`.

Copy hooks and gitmessage:

```sh
cd /path/to/project
~/.local/share/git-tools/bin/git-tools --install --hooks --gitmessage --local --copy
```

Copy hooks and gitmessage to another repository without changing directories:

```sh
~/.local/share/git-tools/bin/git-tools --install --hooks --gitmessage --local --copy --repo /path/to/project
```

Copy only hooks:

```sh
cd /path/to/project
~/.local/share/git-tools/bin/git-tools --install --hooks --local --copy
```

Copy only gitmessage:

```sh
cd /path/to/project
~/.local/share/git-tools/bin/git-tools --install --gitmessage --local --copy
```

Copy mode leaves `core.hooksPath` unchanged. The installer warns if the
effective setting, including a global one, may direct Git to other hooks.

Git shares its default hooks directory across worktrees. Installing or
removing copied hooks from a linked worktree affects the other worktrees
too. The installer warns and prints the shared directory. It leaves files
from older installs in the worktree's private Git directory untouched.

Worktrees also share the local `commit.template` setting. Copy mode writes
`.gitmessage` only in the target worktree, so other worktrees may point to
a missing file. Uninstalling from a worktree with a managed or missing
template can clear the shared `.gitmessage` setting while leaving other
worktrees' files in place. To share one template, use a linked install
for `--gitmessage`.

Copy mode checks all selected destinations before writing hooks or the
template. It replaces only regular files with a complete `git-tools` install
comment, such as `# Installed by git-tools (v1.2.3)`. The one exception is
the exact two-line legacy `pre-commit` hook that runs the default Gitleaks
scan. Any extra content prevents that upgrade.

An unmanaged file, symlink (including a dangling one), or directory stops
the install. To keep your own `.gitmessage`, omit `--gitmessage`.

The copied `commit-msg` hook still calls the validator from this `git-tools`
checkout, so moving or deleting the checkout requires reinstalling.

### Update Copies Across Projects

After updating your `git-tools` checkout, scan a directory of trusted local
projects. You can also pass a single repository. The default is a read-only
preview:

```sh
~/.local/share/git-tools/bin/git-tools-update ~/Projects
```

The preview groups ready projects by branch, target and installed version.
It groups projects needing review by reason and lists each error separately.
Current, linked and skipped projects appear in the totals. Use `-v` or
`--verbose` for the full table with a row per repository.

The first line shows the source version. Versions beside the targets record
when the files were copied. Different hook versions appear as
`pre-commit/commit-msg`. The updater ignores changes to the version comment
unless you pass `--refresh-version`. Use the same options for preview and apply.

| Status | Meaning |
| --- | --- |
| `READY` | The listed copies can be refreshed on the displayed branch. |
| `CURRENT` | The selected copies already match. |
| `LINKED` | Git uses this checkout directly. |
| `REVIEW` | Check the reason shown, such as a dirty tree, untracked template, redirected hooks or unrecognized file contents. |
| `SKIP` | Source checkout, linked worktree or separate Git directory. |
| `ERROR` | Discovery or a Git query failed. |

Hooks-only installs can be `CURRENT` without a `.gitmessage` file. If
`commit.template` points to a missing `.gitmessage`, the updater reports
`REVIEW` and leaves the repository untouched. Restore the file or correct
the setting. Repositories with copied files also show `REVIEW` until the
first commit, even when the copies match.

Discovery stops at the first repository in each directory tree. It skips
bare repositories and doesn't follow directory symlinks. Repositories
without evidence of a `git-tools` installation are omitted. Hooks in a
main checkout are shared with its linked worktrees.

Choose **one** of these commands. Both show the batch and ask for confirmation
before updating `READY` repositories. Check the branches before accepting.

```sh
# Leave changed templates in the working tree for manual review.
~/.local/share/git-tools/bin/git-tools-update ~/Projects --apply

# Commit each changed, tracked .gitmessage on its current branch.
~/.local/share/git-tools/bin/git-tools-update ~/Projects --apply --commit
```

For example, here `api` and `web` receive template commits, `worker` gets
only new hooks, and `billing` keeps its staged changes:

```text
git-tools v2.0.1  /home/me/Projects
READY  [main] .gitmessage (v2.0.0): api, web
READY  [main] hooks (v2.0.0): worker
REVIEW dirty working tree or index: billing
READY: 3 | REVIEW: 1 | CURRENT: 1 | Planned local commits: 2
Proceed? [y/N] y
UPDATED api  commit 01568eece679
UPDATED web  commit c8298b6ef407
UPDATED worker
Updated: 3 | Verified commits: 2 | Failed: 0
```

The updater rechecks each repository and uses the existing copy installer
only for targets already installed there. It checks older copies against
the local `git-tools` history. Shallow checkouts may lack the history
needed to recognize an older file. Review those copies individually.

Hook-only updates create no commit. Commits run the installed hooks and
honor signing settings. A custom commit hook can stage extra files, so
`--commit` leaves projects with custom commit hooks or a custom hooks
directory for review. Use `--apply` alone and commit those changes manually.
The updater never pushes. `--yes` with `--apply` accepts the whole displayed
batch without prompting.

Review and skip rows are informational. A scan or update error returns
a nonzero exit status. Other projects can still succeed. Check the working
tree and `HEAD` of a failed project before retrying: an install or rejected
commit can leave local changes in place.

### Compatibility Wrappers

The old wrapper scripts still work and install or uninstall both hooks and
gitmessage by default:

```sh
~/.local/share/git-tools/bin/install-hooks --local --copy
~/.local/share/git-tools/bin/uninstall-hooks --local --copy
```

Use `--no-template` with `install-hooks` to install only hooks. Both wrappers
accept `--repo PATH`. Quote paths containing spaces or wildcard characters:

```sh
~/.local/share/git-tools/bin/install-hooks --local --repo "/path/to/my project"
```

## Migrating the Agent Commit Skill

The `git-commit-guidance` skill now lives in the `ai-skill-definitions`
repository. Existing copies keep working. Before installing the catalog,
move any copy installed by `git-tools` out of the target directory as a
backup. The catalog installer refuses to overwrite an unmanaged copy.

## Uninstall

Linked uninstall removes only `core.hooksPath` and `commit.template` values
that exactly match this checkout in the selected scope. Other values stay
in place. Missing entries are harmless, and Git write errors stop the command.
Uninstall linked settings before moving the checkout.

Remove global linked hook and gitmessage configuration:

```sh
~/.local/share/git-tools/bin/git-tools --uninstall --hooks --gitmessage --global
```

Remove local linked hooks only:

```sh
cd /path/to/project
~/.local/share/git-tools/bin/git-tools --uninstall --hooks --local
```

Remove copied hooks and gitmessage from one repository:

```sh
cd /path/to/project
~/.local/share/git-tools/bin/git-tools --uninstall --hooks --gitmessage --local --copy
```

Remove copied hooks and gitmessage from another repository:

```sh
~/.local/share/git-tools/bin/git-tools --uninstall --hooks --gitmessage --local --copy --repo /path/to/project
```

Copied uninstall removes only regular files with a complete `git-tools`
install comment. It leaves symlinks, unmanaged files, and directories alone.

For a managed or missing template, uninstall removes every local
`commit.template` value equal to `.gitmessage` or its absolute path in the
target worktree. Other values stay in place. If no value matches, the
template stays in place too. Git configuration errors stop the command
before it removes the template or hooks.

## Check Installation

```sh
~/.local/share/git-tools/bin/doctor
```

`bin/doctor` prints Git, Python, Gitleaks, `core.hooksPath`,
`commit.template`, and the status of copied files. Inside a repository it
checks the shared hooks directory and the current worktree's `.gitmessage`.

## Hooks

### `hooks/pre-commit`

Runs Gitleaks against staged changes:

```sh
gitleaks git --pre-commit --staged --no-banner --no-color --verbose --redact
```

To use a custom Gitleaks config, set `GITLEAKS_CONFIG`:

```sh
GITLEAKS_CONFIG=/path/to/gitleaks.toml git commit
```

The optional [`config/gitleaks.toml`](config/gitleaks.toml) extends the
built-in Gitleaks rules. Keep `useDefault = true` under `[extend]` when
adding shared rules or allowlists. The hook only selects this file when
you point `GITLEAKS_CONFIG` at it.

The pre-commit hook scans only staged changes so commits stay fast and focused.
To audit existing repository history, run a full Gitleaks scan manually:

```sh
gitleaks git --no-banner --no-color --verbose --redact
```

Run a full scan before public releases or after importing commits that may have
been created without these hooks.

### `hooks/commit-msg`

Runs the Python validator in `lib/git_tools/commit_msg_check.py`.

The validator expects commit messages in this general form:

```text
<type>(<scope>)!: <subject>

<body explaining why the change is needed>

<footer>
```

The scope and `!` marker are optional, but breaking-change commits must include
both `!` in the title and a `BREAKING CHANGE:` footer.

## Commit Message Rules

Allowed commit types:

```text
feat, fix, refactor, perf, docs, test, build, ci, chore, style, revert
```

Subject rules:

- Maximum 50 characters.
- Must start with a capital letter.
- Must not end with a period.
- Must start with an imperative verb listed in the
  [commit template](templates/gitmessage), such as `Allow` or `Discard`.

Body rules:

- Body is required by default.
- Body lines must be 72 characters or shorter.
- The body should explain why the change is needed, not just what changed.
- Leading and trailing blank lines are ignored, matching Git's cleanup of
  editor/template padding around the commit message.
- Git-generated verbose sections beginning at the exact scissors marker are
  ignored so a diff added by `git commit -v` is not validated as body text.
- When using `git commit -m`, pass a wrapped body as one body `-m` argument with
  literal newlines. Git treats repeated body `-m` flags as separate paragraphs.
- Do not use one `-m` per wrapped body line; use one multi-line body `-m` or
  `git commit -F -` with a heredoc.

Footer rules:

```text
BREAKING CHANGE: <details>
Closes: #123
Refs: #123
Refs: PR #123
Refs: #123 / PR #456
Co-authored-by: Name <email@example.com>
Signed-off-by: Name <email@example.com>
```

Footer lines must be 72 characters or shorter. A sign-off from `git commit -s`
is optional and does not replace the required body. Consecutive paragraphs at
the end of the message containing only supported footer lines form one footer
section, even when Git inserts a blank line before the sign-off.

### Examples

Valid commit message:

```text
feat(auth): Add password reset flow

Explain why account recovery is needed and how this improves
support outcomes without changing existing login behavior.

Closes: #123
```

Valid breaking-change commit:

```text
feat(api)!: Rename user identifier field

Explain why the API field needs to change and how clients should
migrate safely during the next release window.

BREAKING CHANGE: Rename user_id to account_id in API responses.
```

Invalid subject-only commit, because the body is required:

```text
fix(auth): Fix password reset redirect
```

## Testing

Run the commit-message validator fixtures:

```sh
make test
```

Run all checks locally before committing:

```sh
make verify
```

Show available Make targets:

```sh
make help
```

Useful targets:

| Target | Description |
| --- | --- |
| `make bootstrap` | Install local copies of the hooks and template, run diagnostics, and verify. |
| `make lint` | Check shell script syntax with `sh -n`. |
| `make test` | Run the commit-message validator fixtures. |
| `make test-commit-msg` | Run the commit-message validator fixtures directly. |
| `make smoke-test` | Check copy install and uninstall flows in a temporary repo. |
| `make test-update` | Check batch previews, updates and local commits in temporary repositories. |
| `make verify` | Run `lint`, `test`, `smoke-test` and `test-update`. |
| `make clean` | Explain automatic cleanup. This compatibility target deletes nothing. |

Each smoke test uses `mktemp -d` to create a private directory under
`$TMPDIR` (default `/tmp`) and isolates Git configuration for the run.
It removes only its own directory on exit, including on HUP, INT, or TERM.
Concurrent runs can share the same temporary parent directory.

The Makefile is a thin task runner. Checks can also be run directly:

```sh
bin/test-commit-msg
bin/test-smoke
python3 -B tests/test_update.py
```

Commit-message fixtures live in `tests/commit-msg/`:

- Put valid examples in `tests/commit-msg/valid/*.txt`. The runner discovers
  them automatically.
- Put invalid examples in `tests/commit-msg/invalid/*.txt`. Add a
  `check_fixture` call in `bin/test-commit-msg` with the start of the
  expected error, such as `body is required`.
- Put comment-prefix cases in `tests/commit-msg/configured/*.txt`. Register
  each with `valid` or an expected error and the two Git settings to test.
- Each fixture is a full commit message, not just a subject line.

Invalid cases must exit with status 1 and report the expected validation
error. The runner prints the validator output on failure and reports missing
or unregistered cases.

After adding or changing fixtures, run:

```sh
make test-commit-msg
```

## Project Structure

High-level layout:

```text
git-tools/
|-- assets/       README branding assets
|-- bin/          CLI entrypoints and test scripts
|-- config/       Optional Gitleaks configuration with built-in rules
|-- hooks/        Source hooks for linked and copied installs
|-- lib/          Commit message validator and copy renderer
|-- templates/    Source commit message template
`-- tests/        Commit-message fixtures and updater tests
```

## Local Hooks Are Guardrails

Local Git hooks can usually be bypassed with `git commit --no-verify`. Treat
these hooks as a developer-experience guardrail, not as the only enforcement
layer. For shared repositories, run important checks again in CI or server-side
hooks.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for
details.
