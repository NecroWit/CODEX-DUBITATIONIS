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
        first = self.git("rev-parse", "origin/main")
        self.repo.publish(raw)
        with self.assertRaises(ValueError):
            self.repo.publish(raw + "# conflicting text")
        self.assertEqual(first, self.git("rev-parse", "origin/main"))
        self.assertEqual(original, self.git("rev-parse", "HEAD"))
        self.assertEqual(staged, self.git("status", "--porcelain"))
        self.assertNotIn(b"local", self.git("ls-tree", "-r", "origin/main"))
        self.assertEqual([raw], self.repo.find(KnowledgeQuery()))

    def test_refuse_unexpected_origin(self):
        with self.assertRaises(ValueError):
            self.repo.check_origin("NecroWit/CODEX-DUBITATIONIS")
