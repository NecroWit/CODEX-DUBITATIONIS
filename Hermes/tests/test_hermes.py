import unittest
from queue import Empty

from hermes import Hermes


class _Client:
    def __init__(self):
        self.calls = []

    def chat(self, model, messages):
        self.calls.append((model, messages))
        return f"response {len(self.calls)}"


class HermesTests(unittest.TestCase):
    def setUp(self):
        self.client = _Client()
        self.hermes = Hermes(self.client)
        self.hermes.register("a", "prime", "model-a", "system a")
        self.hermes.register("b", "prime", "model-a", "system b")
        self.hermes.register("c", "mnemon", "model-c")

    def test_session_contexts_are_independent_and_reusable(self):
        self.hermes.ask("a", "first a")
        self.hermes.ask("b", "first b")
        self.hermes.ask("a", "second a")

        self.assertEqual(self.client.calls[1][1], [
            {"role": "system", "content": "system b"},
            {"role": "user", "content": "first b"},
        ])
        self.assertEqual(self.client.calls[2][1], [
            {"role": "system", "content": "system a"},
            {"role": "user", "content": "first a"},
            {"role": "assistant", "content": "response 1"},
            {"role": "user", "content": "second a"},
        ])

    def test_delivery_and_modus_change_do_not_invoke_model(self):
        payload = "id: contribution:test\ncontent: |\n  Content.\n"
        self.assertEqual(set(self.hermes.send_to_modus("prime", payload)), {"a", "b"})
        self.hermes.set_modus("b", "mnemon")
        self.assertEqual(set(self.hermes.send_to_modus("mnemon", "next")), {"b", "c"})
        self.assertEqual(self.hermes.receive("a"), payload)
        self.assertEqual(self.hermes.receive("b"), payload)
        self.assertEqual(self.hermes.receive("b"), "next")
        self.assertEqual(self.hermes.receive("c"), "next")
        with self.assertRaises(Empty):
            self.hermes.receive("a")
        self.assertEqual(self.client.calls, [])

    def test_different_model_per_session(self):
        self.hermes.ask("a", "task")
        self.hermes.ask("c", "task")
        self.assertEqual([model for model, _ in self.client.calls],
                         ["model-a", "model-c"])


if __name__ == "__main__":
    unittest.main()
