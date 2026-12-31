"""Forum graph projection over a real, isolated local Git remote."""

import unittest
from unittest.mock import patch

import yaml

from forum_catalog import ForumCatalog
from forum_index import project
from test_git_forum import GitFixture


def record(key, *targets, revision=1, kind="contribution"):
    return yaml.safe_dump({
        "schema_version": "0.2", "id": key, "revision": revision, "type": kind,
        "title": "Тема", "content": "full payload",
        "relations": [dict(type="related_to", target=t, revision=r) for t, r in targets],
    }, allow_unicode=True)


class ForumIndexTests(GitFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.directory = self.root / "Forum"
        self.directory.mkdir()

    def commit(self):
        self.git("add", "Forum")
        self.git("commit", "-m", "Fixture")
        self.git("push", "origin", "HEAD:refs/heads/forum-live")

    def load_catalog(self):
        return ForumCatalog.load(self.repo, {})

    def test_incremental_catalog_and_selective_read(self):
        for i, raw in enumerate([record("h", kind="hypothesis"), record("h", revision=2),
                                 record("a", ("h", 1)), record("b", ("a", 1)),
                                 record("other", ("h", "latest"), ("missing", 2))]):
            (self.directory / f"{i}.yaml").write_text(raw, encoding="utf-8")
        self.commit()
        catalog = self.load_catalog()
        self.assertEqual(len(catalog.items), 5)
        self.assertEqual(catalog.incoming["h", 1], [("a", 1)])
        self.assertTrue(catalog.index.changed)
        self.repo.publish_index(catalog.index.head, catalog.index.encode())
        self.git("merge", "--ff-only", "origin/forum-live")
        text = self.git("show", "origin/forum-live:Forum.index.yaml").decode()
        self.assertIn("latest", text)
        self.assertIn("missing", text)
        self.assertNotIn("full payload", text)
        with patch("forum_index.project", side_effect=AssertionError("reparsed unchanged AKF")):
            catalog = self.load_catalog()
        self.assertFalse(catalog.index.changed)
        with patch.object(self.repo, "read_blobs", wraps=self.repo.read_blobs) as read:
            index = catalog.items.index(catalog.entries["h", 1])
            self.assertEqual([m.key for m in catalog.open(self.repo, index)],
                             [("h", 1), ("a", 1), ("b", 1)])
            self.assertEqual(len(read.call_args.args[0]), 3)
        (self.directory / "2.yaml").write_text(record("a", ("h", 2)), encoding="utf-8")
        (self.directory / "3.yaml").unlink()
        self.commit()
        with patch("forum_index.project", wraps=project) as parse:
            updated = self.load_catalog()
            self.assertEqual(parse.call_count, 1)
        self.assertNotIn(("b", 1), updated.entries)
        self.assertEqual(updated.incoming["h", 1], [])
        self.assertEqual(updated.incoming["h", 2], [("a", 1)])

    def test_stale_writer_and_invalid_records_leave_index_untouched(self):
        (self.directory / "a.yaml").write_text(record("a"), encoding="utf-8")
        self.commit()
        before = self.load_catalog().index
        self.repo.publish_index(before.head, before.encode())
        self.git("merge", "--ff-only", "origin/forum-live")
        with self.assertRaisesRegex(RuntimeError, "changed"):
            self.repo.publish_index(before.head, before.encode())
        for bad in ("broken: [", record("a", ("b", 1))):
            (self.directory / "b.yaml").write_text(bad, encoding="utf-8")
            self.commit()
            with self.assertRaises(ValueError):
                self.load_catalog()
            self.assertEqual(before.encode(), self.git("show", "origin/forum-live:Forum.index.yaml"))
