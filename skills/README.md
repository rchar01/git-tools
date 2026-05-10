# Installable Skills

This directory contains skills that ship with `git-tools` but are not
auto-loaded from the project.

Install them when you want the guidance globally available to agents.

Current skill:

- `git-commit-guidance/`: hook-friendly Git commit workflow and `git commit -m`
  body wrapping guidance for agents

Install globally:

```sh
make install-skill
```

Remove later:

```sh
make uninstall-skill
```

Use `SKILLS_DIR=/path/to/skills make install-skill` to install into a custom
skill directory.
