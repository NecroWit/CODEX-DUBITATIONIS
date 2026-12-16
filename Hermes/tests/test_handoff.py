import unittest

from handoff import AUTHOR, REVIEWER, exchange


class _Client:
    def __init__(self):
        self.calls = []
        self.answers = iter(("id: contribution:trial:author\ncontent: |\n  Proposal.\n",
                             "id: contribution:trial:review\ncontent: |\n  Objection.\n"))

    def chat(self, model, messages):
        self.calls.append((model, messages))
        return next(self.answers)


class HandoffTests(unittest.TestCase):
    def test_two_independent_contexts_exchange_unchanged_messages(self):
        client = _Client()
        events = []
        task = "Evaluate a proposal."
        proposal, review = exchange(client, "test-model", task,
                                    lambda route, payload: events.append((route, payload)))

        self.assertEqual(len(client.calls), 2)
        author_model, author = client.calls[0]
        reviewer_model, reviewer = client.calls[1]
        self.assertEqual((author_model, reviewer_model), ("test-model", "test-model"))
        self.assertIn(AUTHOR, author[0]["content"])
        self.assertNotIn(REVIEWER, author[0]["content"])
        self.assertIn(REVIEWER, reviewer[0]["content"])
        self.assertNotIn(AUTHOR, reviewer[0]["content"])
        self.assertEqual(author[1]["content"], task)
        self.assertEqual(reviewer[1], {"role": "user", "content": proposal})
        self.assertEqual(events, [("Author → Reviewer", proposal), ("Reviewer → Author", review)])


if __name__ == "__main__":
    unittest.main()
