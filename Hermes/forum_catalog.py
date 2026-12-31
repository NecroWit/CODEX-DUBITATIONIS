"""Compact Forum index. Retain metadata by Git object ID, never the whole archive."""

from collections import defaultdict, deque
from dataclasses import dataclass

from forum_index import ForumIndex, ForumSource
from message_graph import Message


@dataclass(frozen=True)
class Entry:
    oid: str
    key: tuple[str, int]
    title: str
    kind: str
    author: str
    targets: tuple


class ForumCatalog:
    def __init__(self, entries=(), index=None):
        self.index = index
        self.entries = {entry.key: entry for entry in entries}
        self.incoming = defaultdict(list)
        self.targets = {}
        for entry in self.entries.values():
            self.targets[entry.key] = entry.targets
            for key in dict.fromkeys(entry.targets):
                self.incoming[key].append(entry.key)
        self.items = sorted(self.entries.values(), key=lambda e: (
            e.kind != "task", -len(self.incoming[e.key]), e.kind, e.title.casefold(), -e.key[1]))

    @classmethod
    def load(cls, source: ForumSource, names):
        index = ForumIndex.load(source)
        entries = []
        for oid, node in index.nodes.items():
            msg = Message("", node)
            title = node.get("content") or node.get("title") or node["id"]
            targets = tuple((key, rev) for key, rev, _ in msg.links() if type(rev) is int)
            entries.append(Entry(oid, msg.key, str(title), node["type"], msg.author(names), targets))
        return cls(entries, index)

    def open(self, source: ForumSource, index):
        root = self.items[index]
        keys = linked_order(root.key, self.incoming, self.targets)
        # Include direct references, without recursively loading unrelated threads.
        included = set(keys)
        keys.extend(key for key in dict.fromkeys(root.targets)
                    if key in self.entries and key not in included)
        ids = [self.entries[key].oid for key in keys]
        messages = []
        for key, raw in zip(keys, source.read_blobs(ids), strict=True):
            message = Message.read(raw.decode("utf-8"))
            if message.key != key:
                raise ValueError(f"Index and AKF identity disagree for {key}.")
            messages.append(message)
        return messages


def linked_order(root, incoming, targets):
    """Collect incoming links, placing dependencies before replies where possible."""
    found = {}
    queue = deque([root])
    while queue:
        key = queue.popleft()
        if key not in found:
            found[key] = None
            queue.extend(incoming.get(key, ()))
    pending = {key: set(targets[key]).intersection(found) for key in found if key != root}
    ordered = [root]
    ready = deque()
    for key, parents in pending.items():
        parents.discard(root)
        if not parents:
            ready.append(key)
    while pending:
        key = ready.popleft() if ready else next(iter(pending))
        ordered.append(key)
        del pending[key]
        for child in incoming.get(key, ()):
            if child in pending and key in pending[child]:
                pending[child].remove(key)
                if not pending[child]:
                    ready.append(child)
    return ordered
