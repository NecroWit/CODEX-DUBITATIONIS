"""Compose the desktop Forum run independently of the manual two-AID trial."""

from contextlib import contextmanager
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from composition import create_external_orchestrator
from forum_cycle import ForumExchange, run_cycle
from forum_thread import ForumThread
from git_forum import DEFAULT_FORUM_BRANCH, GitForum
from knowledge_repository import KnowledgeQuery
from message_graph import discussions


def forum_branch(settings):
    return settings["forum"].get("git_branch", DEFAULT_FORUM_BRANCH)


def run_forum(settings, send, aids, topic, rounds, kd, stop, report):
    config = settings["forum"]
    bindings = {aid: config["bindings"][aid] for aid in aids}
    urls = [b["url"] for b in bindings.values()]
    if (len({url.rstrip("/") for url in urls}) != len(aids) or any(b.get("adapter") != "chrome" for b in bindings.values())
            or any(not re.fullmatch(r"https://chatgpt[.]com/c/[0-9a-fA-F-]+/?", url) for url in urls)):
        raise ValueError("Select distinct registered Chrome conversations")
    poll = config.get("git_poll_seconds", 10)
    if not 1 <= poll <= 3600:
        raise ValueError("git_poll_seconds must be 1–3600")
    with open_forum(settings) as (repository, destination):
        thread = ForumThread(repository, poll)
        exchange = ForumExchange(thread, send, config["chrome_timeout_seconds"], stop, report)
        execution = create_external_orchestrator(
            {**settings, "forum": {**config, "bindings": bindings}}, exchange)

        def deliver(aid):
            return execution.deliver_to_aid(aid, thread.request(aid, destination, repository.branch))

        run_cycle(thread, deliver, aids, topic, rounds, kd, stop, report)


@contextmanager
def open_forum(settings):
    with TemporaryDirectory() as directory:
        repository = GitForum(Path(__file__).resolve().parents[1], Path(directory),
                              branch=forum_branch(settings))
        destination = settings["forum"].get("github_repository", "NecroWit/CODEX-DUBITATIONIS")
        repository.check_origin(destination)
        yield repository, destination


def read_discussions(settings):
    with open_forum(settings) as (repository, _):
        repository.refresh()
        return discussions(repository.find(KnowledgeQuery()))
