"""Discussion display uses explicit revision-pinned relations only."""

import unittest

import yaml

from message_graph import MessageGraph, discussions


def record(key, *targets, revision=1):
    return yaml.safe_dump({
        "id": key, "revision": revision,
        "type": "task" if key.startswith("task:") else "contribution",
        "content": "Тема", "contributors": [{"aid": "a", "role": "author"}],
        "relations": [{"target": target, "revision": 1, "type": "related_to"}
                      for target in targets],
    }, allow_unicode=True)


class MessageGraphTests(unittest.TestCase):
    def test_out_of_order_links_and_revision(self):
        graph = MessageGraph({"a": "Прайм"})
        raw = "# original\n" + record("reply", "parent", "external")
        graph.append(raw)
        graph.append(record("parent", revision=2))
        self.assertEqual(graph.rows()[0]["links"][0]["node"], -1)
        graph.append(record("parent"))
        row = graph.rows()[0]
        self.assertEqual(row["raw"], raw)
        self.assertEqual(row["author"], "Прайм")
        self.assertEqual([edge["node"] for edge in row["links"]], [2, -1])

    def test_history_keeps_branches_and_cycles_once(self):
        root = "task:local:1"
        threads = discussions([record("b", root, "a"), record("a", root),
                               record(root), record("c", "a", "d"), record("d", "c"),
                               record("unrelated"), record("task:local:2")])
        self.assertEqual([[m.key[0] for m in thread] for thread in threads],
                         [[root, "a", "b", "c", "d"], ["task:local:2"]])

    def test_invalid_manual_reply_is_still_readable(self):
        graph = MessageGraph({})
        graph.append("broken: [")
        self.assertEqual(graph.rows()[0]["raw"], "broken: [")
