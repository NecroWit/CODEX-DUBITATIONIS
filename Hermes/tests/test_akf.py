import unittest

import yaml

from akf import create_task, inspect_relation, inspect_result


class AkfTrialTests(unittest.TestCase):
    def test_task_preserves_text_and_has_a_unique_knowledge_id(self):
        content = "Исследуй: разногласия\n\n  Сохрани пробелы.\n"
        task = yaml.safe_load(create_task(content))
        other = yaml.safe_load(create_task(content))
        self.assertEqual(task["content"], content)
        self.assertEqual(task["type"], "task")
        self.assertEqual(task["schema_version"], "0.2")
        self.assertNotEqual(task["id"], other["id"])

    def test_analysis_requires_distinct_id_and_pinned_relation(self):
        original = {"id": "contribution:test:a", "revision": 2}
        response = {"id": "contribution:test:b", "relations": [
            {"type": "related_to", "target": original["id"], "revision": 2}
        ]}
        inspect_relation(original, response)
        response["relations"][0]["revision"] = 1
        with self.assertRaises(ValueError):
            inspect_relation(original, response)

    def test_unstructured_response_is_diagnostic_failure(self):
        with self.assertRaises(ValueError):
            inspect_result("Unstructured response", "a")
