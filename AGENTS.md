# AGENTS.md

## Agent Workflow Expectations

- Read relevant code before editing.
- Prefer minimal changes that match existing patterns.
- Keep `README.md`, `AGENTS.md`, and skill docs current when repository behavior changes.
- If your runtime provides specialized tools or subagents for codebase exploration, use them when the repository structure, ownership boundaries, or relevant files are unclear.
- If your runtime provides specialized tools or subagents for verification, use them for non-trivial test runs, runtime-backed checks, or command-heavy validation.
- If your runtime provides specialized tools or subagents for review, use them after substantial edits to catch regressions, missing updates, or doc/code drift.
- If your runtime provides specialized tools or subagents for research, use them when behavior depends on external tooling or upstream docs.
- Prefer local repository docs, scripts, and configuration first; use web research when local sources are insufficient or freshness matters.
- Summarize any specialist-tool or subagent findings you rely on.
- Do not revert unrelated worktree changes.

## Repo Map

- `bin/git-tools` is the main install/uninstall CLI; `bin/install-hooks` and `bin/uninstall-hooks` are compatibility wrappers.
- `hooks/pre-commit` and `hooks/commit-msg` are source hooks for linked installs and copy installs.
- `lib/git_tools/commit_msg_check.py` owns commit message validation rules.
- `templates/gitmessage` is copied to repo `.gitmessage` by `--gitmessage --local --copy`.
- `skills/git-commit-guidance/SKILL.md` is the installable global commit workflow skill for agents.
- `scripts/install-skill` and `scripts/uninstall-skill` manage the global skill install.
- `bin/test-commit-msg` and `bin/test-smoke` contain test logic; the `Makefile` is intentionally a thin task runner.
- `.forgejo/workflows/verify.yml` runs `make verify` for Forgejo Actions CI.

## Commands

- Run all checks before handoff: `make verify`.
- Run commit message fixture tests: `make test` or `bin/test-commit-msg`.
- Run installer smoke test: `make smoke-test` or `bin/test-smoke`.
- Install the commit guidance skill: `make install-skill`.
- Remove the commit guidance skill: `make uninstall-skill`.
- Check shell syntax only: `make lint`.
- Show available Make targets: `make help`.

## Installer Behavior To Preserve

- `bin/git-tools` requires explicit targets: `--hooks`, `--gitmessage`, or both.
- `--install` is the default action, but user-facing install examples should include it explicitly.
- Linked mode is default and configures Git to point at this checkout.
- `--repo PATH` is supported for local installs and uninstalls targeting another Git repository.
- Copy mode requires `--local --copy` and writes hooks to the target repo's real `.git/hooks` directory.
- Copy mode must not change `core.hooksPath`; warn if it is set because `.git/hooks` may not run.
- Copied gitmessage installs with `git config --local commit.template .gitmessage`.
- Copy install must refuse to overwrite unmanaged hooks; managed files contain an `Installed by git-tools` marker with the install version.
- Copy install may replace the legacy unmarked git-tools `pre-commit` hook that only runs the default Gitleaks command.
- Copied `commit-msg` hooks call the validator from this checkout, so moving the checkout requires reinstalling.

## Commit Message Fixtures

- The validator must ignore Git-generated verbose sections beginning at the
  exact scissors marker while continuing to validate ordinary message content
  that contains the same marker.
- Valid commit messages go in `tests/commit-msg/valid/*.txt`.
- Invalid commit messages go in `tests/commit-msg/invalid/*.txt`.
- Configured-prefix fixtures go in `tests/commit-msg/configured/*.txt` and are
  run explicitly with isolated Git configuration by `bin/test-commit-msg`.
- Fixtures are full commit messages, not just subjects.
- After changing validator rules or fixtures, run `make test` and usually `make verify`.

## Documentation Coupling

- Update `README.md` when install flags, hook behavior, Make targets, or test workflows change.
- Update `NEWS.md` and `CHANGELOG.md` for release-visible changes.
- Update `skills/git-commit-guidance/SKILL.md` when repository commit workflow guidance changes.
- Refresh the repo-local `.gitmessage` after template edits by running `bin/git-tools --install --gitmessage --local --copy`.
