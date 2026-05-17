# git-tools

<div align="center">
  <img src="assets/brand/git-tools-forge-avatar-transparent-512.png" width="256" alt="git-tools logo">
</div>

Personal Git hooks and workflow tools for safer, cleaner commits.

This repository contains reusable Git hook entrypoints, a commit message
validator, a commit message template, and small helper scripts for installing
and checking the setup.

## Features

- Scan staged changes for leaked secrets with Gitleaks before commits.
- Enforce structured commit messages with a `commit-msg` hook.
- Provide a reusable commit message template.
- Install hooks globally, per repository, or by copying into `.git/hooks`.
- Ship installable agent guidance for safe Git commit commands.
- Run a local diagnostic check with `bin/doctor`.
- Run sample validator tests with `bin/test-commit-msg`.

## Requirements

- Git
- POSIX-compatible shell
- Python 3.10+
- Gitleaks, required for the `pre-commit` hook. Install it from
  <https://github.com/gitleaks/gitleaks>.

## Repository structure

```text
git-tools/
├── README.md
├── .forgejo/
│   └── workflows/
│       └── verify.yml
├── LICENSE
├── CHANGELOG.md
├── assets/
│   └── brand/
├── hooks/
│   ├── pre-commit
│   └── commit-msg
├── lib/
│   └── git_tools/
│       ├── __init__.py
│       └── commit_msg_check.py
├── bin/
│   ├── git-tools
│   ├── install-hooks
│   ├── uninstall-hooks
│   ├── doctor
│   ├── test-commit-msg
│   └── test-smoke
├── scripts/
│   ├── install-skill
│   └── uninstall-skill
├── skills/
│   └── git-commit-guidance/
│       └── SKILL.md
├── templates/
│   └── gitmessage
├── config/
│   └── gitleaks.toml
├── Makefile
└── tests/
    └── commit-msg/
        ├── valid/
        └── invalid/
```

## Install

Clone the repo somewhere stable:

```sh
git clone https://codeberg.org/rch/git-tools.git ~/.local/share/git-tools
```

### Main command

Use `bin/git-tools` and choose what to install explicitly:

```sh
git-tools [--install|--uninstall] [--hooks] [--gitmessage] [--global|--local] [--copy] [--repo PATH]
```

Actions:

- `--install` installs selected targets. This is the default, but examples use
  it explicitly for clarity.
- `--uninstall` removes selected targets.

Targets:

- `--hooks` installs or uninstalls Git hooks.
- `--gitmessage` installs or uninstalls the commit message template.

Modes:

- Linked mode is the default. Git config points to files in this `git-tools`
  checkout.
- Copy mode uses `--copy` and writes files into the local repository.
- Use `--repo PATH` with `--local` to target another repository without changing
  directories.

### Linked install

Linked install is the default. Git is configured to use the hooks and commit
template directly from this `git-tools` checkout, so future changes to this repo
apply without reinstalling.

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

### Copied local install

Copied install writes selected files into the local repository. Hooks are copied
to `.git/hooks/`; gitmessage is copied to `.gitmessage` and configured with
`git config --local commit.template .gitmessage`.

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

Copy mode does not change `core.hooksPath`. If `core.hooksPath` is set, Git may
not run hooks copied to `.git/hooks`, and the installer prints a warning.

Copy mode refuses to overwrite existing `pre-commit` or `commit-msg` hooks
unless they were previously installed by `git-tools`. It also upgrades the
legacy unmarked git-tools `pre-commit` hook that only runs the default Gitleaks
scan. Copied hooks and gitmessage include a compact `git-tools` version in the
managed-file comment. The copied `commit-msg` hook still calls the validator
from this `git-tools` checkout, so moving or deleting the checkout requires
reinstalling.

### Compatibility wrappers

The old scripts still work and install/uninstall both hooks and gitmessage by
default:

```sh
~/.local/share/git-tools/bin/install-hooks --local --copy
~/.local/share/git-tools/bin/uninstall-hooks --local --copy
```

Use `--no-template` with `install-hooks` to install only hooks.

### Agent commit skill

Install the bundled `git-commit-guidance` skill when you want agents to have
global guidance for hook-friendly `git commit` commands and body wrapping:

```sh
make install-skill
```

Install into a custom skill directory:

```sh
SKILLS_DIR=/path/to/skills make install-skill
```

Remove it later:

```sh
make uninstall-skill
```

## Uninstall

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

Copied uninstall only removes files that contain the `git-tools` install marker.

## Check installation

```sh
~/.local/share/git-tools/bin/doctor
```

This prints Git, Python, Gitleaks, `core.hooksPath`, `commit.template`, and any
local copied hook/template files when run inside a Git repository.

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

The file `config/gitleaks.toml` is provided as a place to keep shared custom
rules, allowlists, or future Gitleaks configuration.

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

## Commit message rules

Allowed commit types:

```text
feat, fix, refactor, perf, docs, test, build, ci, chore, style, revert
```

Subject rules:

- Maximum 50 characters.
- Must start with a capital letter.
- Must not end with a period.
- Must start with one of the recommended imperative verbs configured in the
  validator.

Body rules:

- Body is required by default.
- Body lines must be 72 characters or shorter.
- The body should explain why the change is needed, not just what changed.
- Leading and trailing blank lines are ignored, matching Git's cleanup of
  editor/template padding around the commit message.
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
```

Footer lines must be 72 characters or shorter.

## Examples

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

## Tests

Run the default test suite:

```sh
make test
```

Run all local checks before committing:

```sh
make verify
```

Available Make targets:

```sh
make help
```

Useful targets:

- `make test` runs the commit-message validator fixtures.
- `make lint` checks shell script syntax with `sh -n`.
- `make smoke-test` checks copy install and uninstall flows in a temporary repo.
- `make install-skill` installs the `git-commit-guidance` skill.
- `make uninstall-skill` removes the `git-commit-guidance` skill.
- `make verify` runs `lint`, `test`, and `smoke-test`.

The Makefile is a thin task runner. Test logic lives in scripts under `bin/`,
so checks can also be run directly:

```sh
bin/test-commit-msg
bin/test-smoke
```

### Add commit message tests

Commit-message fixtures live in `tests/commit-msg/`:

- Put valid examples in `tests/commit-msg/valid/*.txt`.
- Put invalid examples in `tests/commit-msg/invalid/*.txt`.

Each fixture is a full commit message. For example:

```text
fix(auth): Fix password reset redirect

Explain why the redirect was broken and how this change fixes the
issue for users returning from email links.
```

Then run:

```sh
make test-commit-msg
```

### Test the commit message validator

```sh
make test-commit-msg
```

This runs the validator against sample valid and invalid messages in
`tests/commit-msg/`.

## Local hooks are guardrails

Local Git hooks can usually be bypassed with `git commit --no-verify`. Treat
these hooks as a developer-experience guardrail, not as the only enforcement
layer. For shared repositories, run important checks again in CI or server-side
hooks.
