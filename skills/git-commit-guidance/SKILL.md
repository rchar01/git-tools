---
name: git-commit-guidance
description: Guide agents to create safe, hook-friendly Git commits with clear Conventional Commit messages and correctly wrapped -m bodies.
compatibility: opencode
metadata:
  audience: agents
  workflow: git-commit
  domain: version-control
---

# Git Commit Guidance

## Purpose

Use this skill when creating Git commits, drafting commit messages, or fixing a
commit rejected by local hooks.

The goal is to make commits easy for agents while preserving repository-specific
hooks, templates, and message style.

## Safety Rules

- Do not commit unless the user explicitly asks for a commit.
- Inspect `git status --short`, staged changes, unstaged changes, and recent
  commit messages before committing.
- Check `git config --get commit.template`; if it points to a readable file such
  as `.gitmessage`, read it before drafting the commit message.
- Never include likely secrets such as `.env`, credentials, tokens, or private
  keys unless the user explicitly confirms they should be committed.
- Do not use `--no-verify` unless the user explicitly asks for it.
- Do not amend unless the user explicitly asks, or unless a hook-modified commit
  created by you in the current session needs a safe follow-up amend.
- If a commit fails, fix the issue and retry with a new valid commit command.

## Message Shape

Prefer Conventional Commits unless the repository clearly uses another style:

```text
<type>(<scope>): <Subject>

<body explaining why the change is needed>
```

Use the repository's configured template and hook output as the source of truth.

Good body text explains why the change is needed, not only what changed. Wrap
body lines around 72 characters when a repository enforces line limits.

## Agent-Friendly `-m` Usage

Git treats each `-m` after the subject as a separate paragraph. Do not use one
body `-m` per wrapped line.

For a normal commit with one body paragraph, use exactly two `-m` flags:

- first `-m`: subject
- second `-m`: complete body paragraph, including literal wrapped lines

Good, one wrapped body paragraph:

```sh
git commit \
  -m "fix(cli): Migrate legacy Gitleaks hooks" \
  -m "Allow copied installs to replace the old unmarked git-tools hook while
still refusing unrelated unmanaged hooks so project hooks stay safe."
```

This creates:

```text
fix(cli): Migrate legacy Gitleaks hooks

Allow copied installs to replace the old unmarked git-tools hook while
still refusing unrelated unmanaged hooks so project hooks stay safe.
```

Avoid this unless two body paragraphs are intentional:

```sh
git commit \
  -m "fix(cli): Migrate legacy Gitleaks hooks" \
  -m "Allow copied installs to replace the old unmarked git-tools hook while" \
  -m "still refusing unrelated unmanaged hooks so project hooks stay safe."
```

That creates accidental blank-line separation in the body:

```text
fix(cli): Migrate legacy Gitleaks hooks

Allow copied installs to replace the old unmarked git-tools hook while

still refusing unrelated unmanaged hooks so project hooks stay safe.
```

If passing literal newlines through `-m` is awkward, use `git commit -F -` with a
heredoc:

```sh
git commit -F - <<'EOF'
fix(cli): Migrate legacy Gitleaks hooks

Allow copied installs to replace the old unmarked git-tools hook while
still refusing unrelated unmanaged hooks so project hooks stay safe.
EOF
```

Prefer `git commit -F -` for messages with footers or intentionally separate
paragraphs because it shows the exact final message shape.

## Commit Workflow

1. Check the worktree and staged changes.
2. Check `git config --get commit.template` and read the template file when it
   exists.
3. Review recent commit style.
4. Stage only files relevant to the requested commit.
5. Write a concise subject with an allowed type and imperative subject.
6. Add a body when the repository requires one or when the reason is not obvious.
7. Run the commit normally and let hooks run.
8. Report the commit hash and any remaining worktree changes.
