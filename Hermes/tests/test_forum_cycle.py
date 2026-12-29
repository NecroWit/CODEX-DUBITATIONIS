from threading import Event
import time
import unittest

import yaml

from composition import create_external_orchestrator
from forum_cycle import ForumExchange, run_cycle
from forum_thread import ForumThread
from knowledge_repository import KnowledgeQuery
from test_git_forum import GitFixture
from git_forum import GitForum


def answer(payload, aid, name):
    request = yaml.safe_load(payload)
    return yaml.safe_dump(dict(
        schema_version="0.2", id="contribution:" + name, type="contribution",
        revision=1, content="A result", contributors=[dict(aid=aid, role="author")],
        relations=request["relations"],
    ))


class CycleTests(GitFixture, unittest.TestCase):

    def test_rounds_through_router_and_remote(self):
        aids = ["one", "two", "three"]
        settings = {
            "aletheons": [dict(aid=a, modus=a) for a in aids],
            "forum": {"bindings": {
                a: dict(adapter="chrome", url="https://chatgpt.com/c/" + a) for a in aids}},
        }
        stop = Event()
        thread = ForumThread(self.repo, 0.01)
        calls = []
        reports = []

        def report(status, payload):
            if payload:
                reports.append(payload)

        def send(aid, url, payload, cancel):
            calls.append(aid)
            req = yaml.safe_load(payload)
            self.assertIn("ref=forum-live", req["content"])
            self.assertIn("file on branch forum-live", req["content"])
            self.assertEqual(req["relations"][0]["target"], thread.task["id"])
            if len(calls) > 1:
                self.assertEqual(req["relations"][1]["target"], "contribution:" + str(len(calls)-1))
            peer = GitForum(self.root, self.root)
            peer.publish(answer(payload, aid, str(len(calls))))
            return True

        exchange = ForumExchange(thread, send, 10, stop, report)
        execution = create_external_orchestrator(settings, exchange)

        def deliver(aid):
            return execution.deliver_to_aid(aid, thread.request(aid, "test/repo", self.repo.branch))

        run_cycle(thread, deliver, aids, "Question", 2, 0, stop, report)
        self.assertEqual(calls, aids * 2)
        self.assertEqual(self.git("rev-parse", "HEAD"),
                         self.git("--git-dir=remote.git", "rev-parse", "refs/heads/main"))
        self.assertEqual(self.git("--git-dir=remote.git", "rev-list", "--count",
                                  "main..forum-live").strip(), b"7")
        self.assertEqual(len(reports), 7)
        self.assertEqual(len(self.repo.find(KnowledgeQuery())), 7)

    def test_wrong_aid_missing_link_timeout_and_stop(self):
        thread = ForumThread(self.repo, 0.01)
        thread.open("Question")
        payload = thread.request("one", "test/repo", self.repo.branch)
        self.repo.publish(answer(payload, "other", "wrong"))
        unit = yaml.safe_load(answer(payload, "one", "missing"))
        unit["relations"] = []
        self.repo.publish(yaml.safe_dump(unit))
        stop = Event()
        with self.assertRaises(TimeoutError):
            thread.wait_for_answer("one", time.monotonic() + 0.3, stop)
        stop.set()
        with self.assertRaises(InterruptedError):
            thread.wait_for_answer("one", time.monotonic() + 1, stop)

    def test_no_resend_after_failed_claim(self):
        calls = []
        exchange = ForumExchange(None, lambda *args: calls.append(args), 5, Event(), lambda *_: None)
        with self.assertRaises(TimeoutError):
            exchange("one", "url", "request")
        self.assertEqual(len(calls), 1)
