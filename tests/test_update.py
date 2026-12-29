"""Exercise git-tools-update against real installs from an older checkout."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PRE_COMMIT = ".git/hooks/pre-commit"
COMMIT_MSG = ".git/hooks/commit-msg"
TEMPLATE = ".gitmessage"
CHANGE = "# New instructions from the next release\n"


class UpdateTests(unittest.TestCase):
    def setUp(self):
        # The updater checks X_OK on copied hooks, even when invoked via Python.
        parent = tempfile.gettempdir()
        if os.statvfs(parent).f_flag & getattr(os, "ST_NOEXEC", 0):
            parent = ROOT / "tests"
        tmp = tempfile.TemporaryDirectory(prefix="git-tools-update-", dir=parent)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.projects = self.root / "projects"
        self.source = self.root / "git-tools"
        # A caller running inside a hook can export paths that override git -C.
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.root),
            "TMPDIR": str(self.root),
            "GIT_CEILING_DIRECTORIES": str(self.root.parent),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": str(self.root / ".gitconfig"),
            "GIT_OPTIONAL_LOCKS": "0",
        }
        self.git(self.root, "config", "--global", "user.name", "Test")
        self.git(self.root, "config", "--global", "user.email", "test@example.com")
        self.init(self.source)
        (self.source / "bin").mkdir()
        for script in ("bin/git-tools", "bin/git-tools-update"):
            shutil.copy2(ROOT / script, self.source / script)
        for directory in ("hooks", "lib", "templates"):
            shutil.copytree(
                ROOT / directory, self.source / directory,
                ignore=shutil.ignore_patterns("__pycache__"),
            )
        self.commit(self.source)

    def command(self, *args, answer="", status=0):
        result = subprocess.run(
            args, cwd=self.root, env=self.env, text=True, input=answer,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        self.assertEqual(result.returncode, status, f"{args}\n{result.stdout}")
        return result.stdout.rstrip()

    def git(self, repo, *args):
        return self.command("git", "-C", repo, *args)

    def init(self, repo):
        self.git(self.root, "init", "-q", "-b", "main", "--template=", repo)

    def commit(self, repo):
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-qm", "Fixture", "--allow-empty")

    def install(self, repo, *targets):
        self.command(
            "sh", self.source / "bin/git-tools", "--install",
            *targets, "--local", "--repo", repo,
        )

    def project(self, name, *targets):
        repo = self.projects / name
        self.init(repo)
        if "--gitmessage" in targets:
            self.install(repo, "--gitmessage", "--copy")
        # Finish fixture commits before installing any Gitleaks hook.
        self.commit(repo)
        if "--hooks" in targets:
            self.install(repo, "--hooks", "--copy")
        return repo

    def upgrade(self):
        for file in ("templates/gitmessage", "hooks/pre-commit"):
            with (self.source / file).open("a") as stream:
                stream.write(CHANGE)
        self.commit(self.source)

    def update(self, directory, *flags, **kwargs):
        return self.command(
            "python3", "-B", self.source / "bin/git-tools-update",
            directory, *flags, **kwargs,
        )

    def snapshot(self, repo):
        files = {}
        for name in (TEMPLATE, PRE_COMMIT, COMMIT_MSG, ".git/config"):
            path = repo / name
            files[name] = (path.is_symlink(), path.read_bytes() if path.exists() else None)
        head = self.git(repo, "rev-parse", "HEAD")
        return files, head, self.git(repo, "status", "--porcelain")

    def assert_status(self, output, repo, status):
        # Match the repository row, not the summary counts.
        rows = [line for line in output.splitlines() if repo.name in line]
        self.assertTrue(any(status in line for line in rows), output)

    def test_compact_preview_and_full_inventory(self):
        self.project("api", "--gitmessage")
        self.project("group/worker", "--gitmessage")
        long_name = "team/a long project name with spaces"
        self.project(long_name, "--gitmessage")
        docs = self.project("docs", "--gitmessage")
        self.git(docs, "checkout", "-qb", "pages")
        version = self.git(self.source, "describe", "--tags", "--always")
        self.upgrade()
        current = self.project("already-current", "--gitmessage")

        output = self.update(self.projects)
        self.assertIn(f"READY  [main] .gitmessage ({version}): api, group/worker", output)
        self.assertIn(f"READY  [pages] .gitmessage ({version}): docs", output)
        self.assertIn(f"\n  {long_name}\n", output)
        self.assertIn("READY: 4 | CURRENT: 1", output)
        self.assertNotIn(current.name, output)

        full = self.update(self.projects, "--verbose")
        self.assertIn("REPOSITORY", full)
        self.assert_status(full, current, "CURRENT")
        self.assert_status(full, docs, "READY")

    def test_preview_and_confirmation(self):
        repo = self.project("one [project]", "--hooks", "--gitmessage")
        self.upgrade()
        before = self.snapshot(repo)
        self.assert_status(self.update(repo), repo, "READY")
        self.assertEqual(self.snapshot(repo), before)
        self.update(repo, "--commit", status=2)
        self.update(repo, "--apply", answer="no\n", status=1)
        self.assertEqual(self.snapshot(repo), before)

        self.update(repo, "--apply", answer="yes\n")
        for file in (TEMPLATE, PRE_COMMIT):
            self.assertIn(CHANGE, (repo / file).read_text())
        self.assertEqual(self.git(repo, "status", "--porcelain"), " M .gitmessage")

    def test_recursive_commit_only_updates_tracked_template_once(self):
        repo = self.project("group/project", "--gitmessage")
        hooks = self.project("hooks", "--hooks")
        self.project("outer")
        nested = self.project("outer/inner", "--gitmessage")
        untouched = self.snapshot(nested)
        remote = self.root / "origin.git"
        self.git(repo, "clone", "--bare", ".", remote)
        self.git(repo, "remote", "add", "-f", "origin", remote)
        self.git(repo, "branch", "--set-upstream-to=origin/main")
        head = self.git(repo, "rev-parse", "HEAD")
        hooks_head = self.git(hooks, "rev-parse", "HEAD")
        self.upgrade()

        flags = ("--apply", "--commit", "--yes")
        output = self.update(self.projects, *flags)
        self.assert_status(output, hooks, "READY")
        self.assertIn("Planned local commits: 1", output)
        self.assertIn("UPDATED group/project  commit ", output)
        self.assertIn("Updated: 2 | Verified commits: 1 | Failed: 0", output)
        self.assertEqual(self.git(repo, "rev-parse", "HEAD^"), head)
        self.assertEqual(self.git(repo, "diff", "--name-only", head, "HEAD"), TEMPLATE)
        self.assertIn(CHANGE, (repo / TEMPLATE).read_text())
        self.assertEqual(self.git(repo, "status", "--porcelain"), "")
        self.assertFalse((repo / PRE_COMMIT).exists())
        self.assertEqual(self.git(hooks, "rev-parse", "HEAD"), hooks_head)
        self.assertIn(CHANGE, (hooks / PRE_COMMIT).read_text())
        self.assertFalse((hooks / TEMPLATE).exists())
        self.assertEqual(self.snapshot(nested), untouched)

        before = self.snapshot(repo), self.snapshot(hooks)
        output = self.update(self.projects, "--verbose", *flags)
        for project in (repo, hooks):
            self.assert_status(output, project, "CURRENT")
        self.assertEqual((self.snapshot(repo), self.snapshot(hooks)), before)
        self.assertEqual(self.git(remote, "rev-parse", "HEAD"), head)
        self.assertEqual(self.update(self.projects).splitlines()[-1], "READY: 0 | CURRENT: 2")

    def test_template_change_preserves_hooks_and_runs_checks(self):
        repo = self.project("both", "--hooks", "--gitmessage")
        hooks = [(repo / name).read_bytes() for name in (PRE_COMMIT, COMMIT_MSG)]
        # Exercise the installed hooks with a stand-in for the external scanner.
        scanner = self.root / "gitleaks"
        scanner.write_text('#!/bin/sh\ngit diff --cached --name-only >"$HOME/scanned"\n')
        scanner.chmod(0o700)
        self.env["PATH"] = f"{self.root}:{self.env['PATH']}"
        with (self.source / "templates/gitmessage").open("a") as stream:
            stream.write(CHANGE)
        self.commit(self.source)
        self.update(repo, "--apply", "--commit", "--yes")
        self.assertEqual((self.root / "scanned").read_text(), ".gitmessage\n")
        self.assertEqual(hooks, [(repo / name).read_bytes() for name in (PRE_COMMIT, COMMIT_MSG)])
        self.assertIn("chore(template):", self.git(repo, "log", "-1", "--format=%s"))

    def test_recheck_after_confirmation(self):
        repo = self.project("changed", "--gitmessage")
        self.upgrade()
        before = self.snapshot(repo)
        with subprocess.Popen(
            ["python3", "-B", self.source / "bin/git-tools-update", repo, "--apply"],
            cwd=self.root, env=self.env, text=True, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        ) as process:
            for line in process.stdout:
                if "Planned local commits:" in line:
                    break
            self.git(repo, "checkout", "-qb", "different-branch")
            output, _ = process.communicate("yes\n", timeout=10)
        self.assertEqual(process.returncode, 1, output)
        self.assertIn("changed since preview", output)
        self.assertEqual(self.snapshot(repo), before)

    def test_inherited_settings_and_repository_paths(self):
        repo = self.project("settings", "--hooks", "--gitmessage")
        self.upgrade()
        before = self.snapshot(repo)
        original_env = self.env
        for key in ("core.hooksPath", "commit.template"):
            with self.subTest(key=key):
                self.env = {
                    **original_env, "GIT_DIR": str(self.source / ".git"),
                    "GIT_WORK_TREE": str(self.source), "GIT_CONFIG_COUNT": "1",
                    "GIT_CONFIG_KEY_0": key, "GIT_CONFIG_VALUE_0": "custom",
                }
                output = self.update(repo, "--apply", "--yes")
                self.env = original_env
                self.assert_status(output, repo, "REVIEW")
                self.assertEqual(self.snapshot(repo), before)

    def test_exact_repository_path_and_source_permissions(self):
        self.source = self.source.rename(self.root / "git-tools\n")
        neighbor = self.project("name", "--gitmessage")
        repo = self.project("name\n")
        self.upgrade()
        self.install(repo, "--gitmessage", "--copy")
        self.assertIn(CHANGE, (repo / TEMPLATE).read_text())
        self.assertNotIn(CHANGE, (neighbor / TEMPLATE).read_text())
        hook = self.source / "hooks/pre-commit"
        hook.chmod(0o644)
        self.update(neighbor, "--apply", "--yes")
        self.assertIn(CHANGE, (neighbor / TEMPLATE).read_text())
        self.assertFalse(os.access(hook, os.X_OK))

    def test_render_failure_preserves_copies(self):
        repo = self.project("render", "--hooks", "--gitmessage")
        before = self.snapshot(repo)
        self.upgrade()
        renderer = self.source / "lib/git_tools/render-copy"
        renderer.write_text('if [ "$1" = commit-msg ]; then exit 1; fi\n' + renderer.read_text())
        self.command("sh", self.source / "bin/git-tools", "--install", "--hooks",
                     "--gitmessage", "--local", "--copy", "--repo", repo, status=1)
        self.assertEqual(self.snapshot(repo), before)

    def test_version_only_change_requires_refresh(self):
        repo = self.project("older", "--hooks", "--gitmessage")
        before = self.snapshot(repo)
        self.commit(self.source)  # Only the version stamp changes.
        self.assert_status(self.update(repo, "-v", "--apply", "--yes"), repo, "CURRENT")
        self.assertEqual(self.snapshot(repo), before)
        self.update(repo, "--refresh-version", "--apply", "--yes")
        version = self.git(self.source, "describe", "--tags", "--always")
        for file in (TEMPLATE, PRE_COMMIT, COMMIT_MSG):
            self.assertIn(f"Installed by git-tools ({version})", (repo / file).read_text())

    def test_no_commits_with_matching_hooks(self):
        repo = self.projects / "fresh"
        self.init(repo)
        self.install(repo, "--hooks", "--copy")
        self.assertIn("REVIEW no commits: fresh", self.update(repo))

        self.git(repo, "config", "commit.template", TEMPLATE)
        output = self.update(repo)
        self.assertIn(
            "REVIEW no commits; commit.template points to missing .gitmessage: fresh", output,
        )
        self.assertEqual(output.splitlines()[-1], "READY: 0 | REVIEW: 1")

    def test_linked_install_before_first_commit(self):
        repo = self.projects / "linked"
        self.init(repo)
        self.install(repo, "--hooks")
        self.assert_status(self.update(repo, "-v"), repo, "LINKED")
        self.install(repo, "--gitmessage")
        self.assert_status(self.update(repo, "-v"), repo, "LINKED")

    def test_missing_configured_template_blocks_hook_updates(self):
        repo = self.project("hooks-only", "--hooks")
        self.assert_status(self.update(repo, "-v"), repo, "CURRENT")
        self.git(repo, "config", "commit.template", TEMPLATE)
        output = self.update(repo)
        self.assertIn("REVIEW commit.template points to missing .gitmessage: hooks-only", output)

        self.upgrade()
        before = self.snapshot(repo)
        output = self.update(repo, "-v", "--apply", "--commit", "--yes")
        self.assert_status(output, repo, "REVIEW: commit.template points to missing .gitmessage")
        self.assertEqual(self.snapshot(repo), before)

    def test_skip_unsafe_copies(self):
        untracked = self.project("untracked")
        self.install(untracked, "--gitmessage", "--copy")
        # A clean status alone cannot show whether the template is tracked.
        (untracked / ".git/info").mkdir(exist_ok=True)
        (untracked / ".git/info/exclude").write_text(".gitmessage\n")
        dirty = self.project("dirty", "--gitmessage")
        (dirty / "work").write_text("pending changes\n")
        self.git(dirty, "add", "work")

        for target, file in (("--gitmessage", TEMPLATE), ("--hooks", PRE_COMMIT)):
            for case in ("edited", "unmanaged", "symlink", "hardlink"):
                repo = self.project(f"{case}-{Path(file).name}", target)
                path = repo / file
                if case == "edited":
                    path.write_text(path.read_text() + "# Local changes\n")
                elif case == "unmanaged":
                    path.write_text("# Project file\n")
                elif case == "hardlink":
                    (self.root / f"linked-{path.name}").hardlink_to(path)
                else:
                    destination = path.rename(self.root / path.name)
                    path.symlink_to(destination)
                if file == TEMPLATE:
                    self.commit(repo)  # Exercise content checks on a clean tree.

        # Updating pre-commit would also replace the edited validator wrapper.
        edited = self.project("edited-commit-msg", "--hooks")
        with (edited / COMMIT_MSG).open("a") as stream:
            stream.write("# Local changes\n")
        partial = self.project("partial", "--hooks")
        (partial / COMMIT_MSG).unlink()
        redirected = self.project("redirected-hooks", "--hooks")
        self.git(redirected, "config", "core.hooksPath", "custom")
        redirected = self.project("redirected-template", "--gitmessage")
        self.git(redirected, "config", "commit.template", "custom")
        linked = self.project("linked")
        self.install(linked, "--hooks", "--gitmessage")
        self.upgrade()

        before = {repo: self.snapshot(repo) for repo in self.projects.iterdir()}
        output = self.update(self.projects, "-v", "--apply", "--yes")
        self.assert_status(output, linked, "LINKED")
        self.assert_status(output, dirty, "REVIEW")
        for repo, state in before.items():
            with self.subTest(repo=repo.name):
                self.assertEqual(self.snapshot(repo), state)

    def test_skip_source_and_linked_worktree(self):
        self.install(self.source, "--gitmessage", "--copy")
        main = self.project("main", "--gitmessage", "--hooks")
        worktree = self.root / "worktree"
        self.git(main, "worktree", "add", "-b", "topic", worktree)
        self.upgrade()
        self.assertIn("hooks shared by multiple worktrees", self.update(main))

        for repo in (self.source, worktree):
            with self.subTest(repo=repo.name):
                before = self.snapshot(repo)
                self.assert_status(self.update(repo, "-v", "--apply", "--yes"), repo, "SKIP")
                self.assertEqual(self.snapshot(repo), before)

    def test_git_error_prevents_update(self):
        repo = self.project("broken", "--gitmessage")
        before = (repo / TEMPLATE).read_bytes()
        self.upgrade()
        with (repo / ".git/config").open("a") as stream:
            stream.write("[unfinished section\n")
        output = self.update(repo, "--apply", "--yes", status=1)
        self.assert_status(output, repo, "ERROR")
        self.assertEqual((repo / TEMPLATE).read_bytes(), before)

    def test_rejected_commit_reports_error(self):
        repo = self.project("reject", "--gitmessage", "--hooks")
        other = self.project("second", "--gitmessage")
        head = self.git(repo, "rev-parse", "HEAD")
        (self.root / "gitleaks").symlink_to(shutil.which("false"))
        self.env["PATH"] = f"{self.root}:{self.env['PATH']}"
        self.upgrade()
        self.update(self.projects, "--apply", "--commit", "--yes", status=1)
        self.assertEqual(self.git(repo, "rev-parse", "HEAD"), head)
        self.assertEqual(self.git(repo, "status", "--porcelain"), " M .gitmessage")
        self.assertIn(CHANGE.rstrip(), self.git(other, "show", "HEAD:.gitmessage"))
        self.assertEqual(self.git(other, "status", "--porcelain"), "")

    def test_commit_skips_custom_hooks_that_can_stage_files(self):
        repo = self.project("extra", "--gitmessage")
        hook = repo / PRE_COMMIT
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\necho fixture > generated-file\ngit add generated-file\n")
        hook.chmod(0o700)
        self.upgrade()
        before = self.snapshot(repo)
        output = self.update(repo, "--apply", "--commit", "--yes")
        self.assert_status(output, repo, "REVIEW")
        self.assertEqual(self.snapshot(repo), before)
        self.update(repo, "--apply", "--yes")
        self.assertEqual(self.git(repo, "status", "--porcelain"), " M .gitmessage")


if __name__ == "__main__":
    unittest.main()
