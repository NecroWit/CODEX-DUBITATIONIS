from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import yaml

from akf import create_task
from knowledge_repository import KnowledgeQuery, KnowledgeRepository
from yaml_knowledge_repository import YamlKnowledgeRepository


class KnowledgeRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.repository: KnowledgeRepository = YamlKnowledgeRepository(self.directory)

    def write(self, filename, record_id, revision=1, **fields):
        payload = yaml.safe_dump({
            "schema_version": "0.2",
            "id": record_id,
            "revision": revision,
            "type": "contribution",
            "content": "Привет.",
            **fields,
        }, allow_unicode=True, sort_keys=False)
        (self.directory / filename).write_bytes(payload.encode("utf-8"))
        return payload

    def test_existing_task_remains_exact_yaml(self):
        original = create_task("Проверь отступы.\n\n  Второй абзац.\n")
        payload = "# Existing comment\r\n" + original.replace("\n", "\r\n")
        self.directory.joinpath("task.yaml").write_bytes(payload.encode("utf-8"))
        task_id = yaml.safe_load(payload)["id"]
        self.assertEqual(self.repository.find(KnowledgeQuery(record_id=task_id)), [payload])

    def test_revisions_are_selected_by_identity_not_filename(self):
        second = self.write("a.yaml", "contribution:x", 2)
        first = self.write("z.yml", "contribution:x", 1)
        other = self.write("b.yaml", "contribution:y", 1)
        self.assertEqual(self.repository.find(KnowledgeQuery()), [first, second, other])
        self.assertEqual(self.repository.find(KnowledgeQuery(record_id="contribution:x")), [first, second])
        self.assertEqual(self.repository.find(KnowledgeQuery(record_id="contribution:x", revision=2)), [second])
        self.assertEqual(self.repository.find(KnowledgeQuery(record_id="contribution:x", revision=3)), [])

    def test_contributor_and_role_match_same_entry(self):
        expected = self.write("expected.yaml", "contribution:a", contributors=[
            {"type": "aletheon", "aid": "a", "role": "author"},
            {"type": "human", "role": "reviewer"},
        ])
        other = self.write("other.yaml", "contribution:b", contributors=[
            {"type": "aletheon", "aid": "a", "role": "reviewer"},
            {"type": "aletheon", "aid": "b", "role": "author"},
        ])
        self.assertEqual(self.repository.find(KnowledgeQuery(contributor_aid="a", contributor_role="author")),
                         [expected])
        self.assertEqual(self.repository.find(KnowledgeQuery(contributor_aid="a")), [expected, other])

    def test_relation_criteria_match_same_entry_and_literal_selector(self):
        expected = self.write("expected.yaml", "contribution:a", relations=[
            {"type": "related_to", "target": "task:x", "revision": 1},
            {"type": "depends_on", "target": "spec:y", "revision": "latest"},
        ])
        self.write("other.yaml", "contribution:b", relations=[
            {"type": "related_to", "target": "task:x", "revision": 2},
            {"type": "depends_on", "target": "spec:y", "revision": 1},
        ])
        self.assertEqual(self.repository.find(KnowledgeQuery(
            relation_target="task:x", relation_type="related_to", relation_revision=1)), [expected])
        self.assertEqual(self.repository.find(KnowledgeQuery(
            relation_target="spec:y", relation_revision="latest")), [expected])

    def test_combines_type_identity_contributor_and_relation(self):
        fields = {
            "contributors": [{"type": "aletheon", "aid": "a", "role": "author"}],
            "relations": [{"type": "related_to", "target": "task:x", "revision": 1}],
        }
        expected = self.write("a.yaml", "contribution:a", **fields)
        self.write("b.yaml", "question:b", type="question", **fields)
        query = KnowledgeQuery(record_type="contribution", contributor_aid="a",
                               relation_target="task:x", relation_revision=1)
        self.assertEqual(self.repository.find(query), [expected])

    def test_scope_and_missing_results(self):
        self.directory.joinpath("README.md").write_text("not an AKF", encoding="utf-8")
        nested = self.directory / "private"
        nested.mkdir()
        nested.joinpath("memory.yaml").write_text("not an AKF", encoding="utf-8")
        self.assertEqual(self.repository.find(KnowledgeQuery()), [])

    def test_duplicate_identity_is_ambiguous_even_if_not_requested(self):
        self.write("one.yaml", "contribution:a")
        self.write("two.yaml", "contribution:a")
        with self.assertRaisesRegex(ValueError, "Duplicate AKF identity"):
            self.repository.find(KnowledgeQuery(record_id="contribution:b"))

    def test_malformed_yaml_and_metadata_are_reported(self):
        path = self.directory / "broken.yaml"
        path.write_text("[broken", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "broken.yaml"):
            self.repository.find(KnowledgeQuery())
        path.unlink()
        self.write("broken.yaml", "contribution:a", relations="not a list")
        with self.assertRaisesRegex(ValueError, "relations"):
            self.repository.find(KnowledgeQuery())

    def test_missing_directory_is_not_an_empty_result(self):
        with self.assertRaises(FileNotFoundError):
            YamlKnowledgeRepository(self.directory / "missing").find(KnowledgeQuery())
