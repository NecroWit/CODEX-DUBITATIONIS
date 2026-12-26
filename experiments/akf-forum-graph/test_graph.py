"""Same consumer, same queries, two data sources. No live participants."""
import unittest
from unittest.mock import patch

import yaml

from knowledge_repository import KnowledgeQuery as Query
from router import Router
from yaml_knowledge_repository import YamlKnowledgeRepository
from recover import PLAN, ROOT, STUDY, recover

MNEMON = "01a1e5bc-dd09-710a-a45e-c39fbb3eea4f"
PRIME = "01a1e5e5-ac92-7920-8f17-0058fd4648d6"
REVIEW = "contribution:forum:recursive-knowledge-scales-mnemon-2026-12-22"


class MemorySample:
    """Test double for well-formed AKF texts. Parse once, preserve the originals."""
    def __init__(self, texts):
        self.rows = {}
        for raw in texts:
            u = yaml.safe_load(raw)
            key = u["id"], u["revision"]
            if key in self.rows:
                raise ValueError("Duplicate identity")
            self.rows[key] = u, raw

    def find(self, query):
        def accepts(row, **criteria):
            return all(value is None or (type(row.get(k)) is type(value) and row[k] == value)
                       for k, value in criteria.items())

        def group(rows, **criteria):
            return (all(v is None for v in criteria.values())
                    or any(accepts(row, **criteria) for row in rows))

        return [raw for _, (u, raw) in sorted(self.rows.items())
                if accepts(u, id=query.record_id, revision=query.revision, type=query.record_type)
                and group(u.get("contributors", []), aid=query.contributor_aid,
                          role=query.contributor_role)
                and group(u.get("relations", []), target=query.relation_target,
                          revision=query.relation_revision, type=query.relation_type)]


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = ROOT / "Forum"
        cls.files = YamlKnowledgeRepository(directory)
        cls.raw = [p.read_bytes().decode() for p in directory.iterdir()
                   if p.suffix.lower() in (".yaml", ".yml") and not p.is_symlink() and p.is_file()]
        cls.memory = MemorySample(reversed(cls.raw))

    def test_sources(self):
        for query in (Query(), Query(record_id=STUDY), Query(record_id=STUDY, revision=1),
                      Query(record_id="missing:trial"), Query(record_type="question",
                      relation_target=PLAN, relation_revision=1), Query(contributor_aid=MNEMON,
                      contributor_role="report author"), Query(relation_target=STUDY,
                      relation_revision="latest")):
            with self.subTest(query=query):
                self.assertEqual(self.files.find(query), self.memory.find(query))
        for repo in (self.files, self.memory):
            self.assertEqual([yaml.safe_load(x)["revision"] for x in repo.find(
                Query(record_id=STUDY)) if yaml.safe_load(x)["revision"] in (1, 2)], [1, 2])
            self.assertEqual(repo.find(Query(record_id=REVIEW, contributor_aid=PRIME,
                                             contributor_role="report author")), [])
            self.assertEqual(repo.find(Query(record_id=REVIEW, relation_target=STUDY,
                                             relation_revision=2)), [])

    def test_context(self):
        graph = recover(self.files)
        self.assertEqual(graph, recover(self.memory))
        core = recover(self.memory, include_questions=False)
        self.assertEqual(set(core), {(STUDY, 1), (STUDY, 2), (PLAN, 1), (REVIEW, 1),
                                     (REVIEW.replace("mnemon", "evolon"), 1)})
        for slug in ("identity", "feedback", "turnover", "context", "modus", "cost"):
            self.assertIn((f"question:forum:recursive-{slug}-2026-12-26", 1), graph)
        self.assertIn(("hypothesis:forum:turnover-selective-recovery-2026-12-26", 1), graph)
        self.assertIn("Foedus", yaml.safe_load(core[STUDY, 2])["content"])
        self.assertIn("withdrew", yaml.safe_load(core[STUDY, 2])["objections"][1]["content"])
        self.assertNotIn("Foedus", yaml.safe_load(core[STUDY, 1])["content"])

    def test_missing_and_unresolved(self):
        old, = self.memory.find(Query(record_id=STUDY, revision=1))
        with self.assertRaisesRegex(LookupError, STUDY):
            recover(MemorySample(x for x in self.raw if x != old), include_questions=False)
        with self.assertRaises(ValueError):
            MemorySample([old, old])
        record = yaml.safe_load(old)
        record["relations"] = [{"type": "related_to", "target": STUDY, "revision": "latest"}]
        with self.assertRaisesRegex(ValueError, "Unresolved selector"):
            recover(MemorySample([yaml.safe_dump(record)]), (STUDY, 1), False)

    def test_delivery(self):
        for repo in (self.files, self.memory):
            raw, = repo.find(Query(record_id=REVIEW, revision=1))
            router = Router()
            a = router.register("test-a", "first")
            b = router.register("test-b", "first")
            router.send_to_aid("test-a", raw)
            self.assertTrue(b.empty())
            router.set_modus("test-a", "second")
            self.assertEqual(router.send_to_modus("first", raw), ("test-b",))
            self.assertEqual(a.get_nowait(), raw)
            self.assertEqual(b.get_nowait(), raw)
            self.assertTrue(a.empty())

    def test_storage_work(self):
        with patch("yaml_knowledge_repository.yaml.safe_load", wraps=yaml.safe_load) as decode:
            self.files.find(Query(record_id=STUDY, revision=1))
            print("YAML parses for one exact query:", decode.call_count)
        with patch.object(self.files, "find", wraps=self.files.find) as reads:
            graph = recover(self.files)
            print("Queries for graph:", reads.call_count)
            self.assertLess(reads.call_count, len(graph))


if __name__ == "__main__":
    unittest.main()
