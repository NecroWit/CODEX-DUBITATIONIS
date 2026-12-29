from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from akf import create_task
from git_forum import GitForum
from knowledge_repository import KnowledgeQuery


class GitFixture:
    def setUp(self):
        if not shutil.which("git"):
            self.skipTest("Git unavailable")
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "--bare", "remote.git")
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Forum test")
        self.git("config", "user.email", "forum@example.invalid")
        self.git("remote", "add", "origin", str(self.root / "remote.git"))
        self.git("commit", "--allow-empty", "-m", "Initial")
        self.git("push", "origin", "main")
        self.git("push", "origin", "HEAD:refs/heads/forum-live")
        self.repo = GitForum(self.root, self.root)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, stderr=subprocess.PIPE)


class GitForumTests(GitFixture, unittest.TestCase):
    def test_append_replay_conflict_and_clean_index_isolation(self):
        original = self.git("rev-parse", "HEAD")
        (self.root / "local").write_text("private")
        self.git("add", "local")
        staged = self.git("status", "--porcelain")
        raw = create_task("Привет!").replace("\n", "\r\n")
        self.repo.publish(raw)
        first = self.git("rev-parse", "origin/forum-live")
        self.repo.publish(raw)
        with self.assertRaises(ValueError):
            self.repo.publish(raw + "# conflicting text")
        self.assertEqual(first, self.git("rev-parse", "origin/forum-live"))
        self.assertEqual(original, self.git("rev-parse", "HEAD"))
        self.assertEqual(staged, self.git("status", "--porcelain"))
        self.assertNotIn(b"local", self.git("ls-tree", "-r", "origin/forum-live"))
        self.assertEqual([raw], self.repo.find(KnowledgeQuery()))

    def test_missing_branch_does_not_fall_back_to_main(self):
        self.repo.refresh()
        self.git("push", "origin", "--delete", "forum-live")
        with self.assertRaises(RuntimeError):
            self.repo.publish(create_task("Must not reach main"))
        self.assertEqual(self.git("rev-parse", "HEAD"),
                         self.git("--git-dir=remote.git", "rev-parse", "refs/heads/main"))

    def test_branch_validation(self):
        for branch in ("main", "MAIN", "", None, "test:refs/heads/main", "../main"):
            with self.assertRaises(ValueError):
                GitForum(self.root, self.root, branch=branch)

    def test_separate_scopes(self):
        self.git("push", "origin", "HEAD:refs/heads/forum/pilot")
        other = GitForum(self.root, self.root, branch="forum/pilot")
        other.publish(create_task("Another scope"))
        self.repo.refresh()
        self.assertEqual(self.repo.find(KnowledgeQuery()), [])

    def test_refuse_unexpected_origin(self):
        with self.assertRaises(ValueError):
            self.repo.check_origin("NecroWit/CODEX-DUBITATIONIS")


class GitDiagnosticsTests(unittest.TestCase):
    def test_gui_helper_only_on_explicit_push(self):
        import os
        from unittest.mock import patch
        repo = GitForum(Path("."), Path("."))
        with patch.dict(os.environ, {}, clear=True), patch("git_forum.subprocess.run") as run:
            run.return_value.returncode = 0
            repo._git("fetch")
            self.assertEqual(run.call_args.kwargs["env"]["GCM_INTERACTIVE"], "never")
            repo._git("push")
            self.assertNotIn("GCM_INTERACTIVE", run.call_args.kwargs["env"])
            self.assertEqual(run.call_args.kwargs["timeout"], 120)
            os.environ["GCM_INTERACTIVE"] = "never"
            repo._git("push")
            self.assertEqual(run.call_args.kwargs["env"]["GCM_INTERACTIVE"], "never")

    def test_failure_categories_keep_credentials_out_of_log(self):
        from unittest.mock import patch
        repo = GitForum(Path("."), Path("."))
        with patch("git_forum.subprocess.run") as run:
            run.return_value.returncode = 128
            for message, expected in [
                ("fatal: could not read Username", "credentials unavailable"),
                ("Permission denied (publickey)", "SSH key"),
                ("GH013", "Branch rules"),
                ("unknown", "Unclassified"),
            ]:
                run.return_value.stderr = (message + " https://secret@example.org").encode()
                with self.assertRaisesRegex(RuntimeError, expected) as caught:
                    repo._git("push")
                self.assertNotIn("secret", str(caught.exception))
