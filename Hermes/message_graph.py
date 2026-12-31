"""In-memory presentation of AKF documents. No storage or routing decisions."""

from dataclasses import dataclass

import yaml


@dataclass
class Message:
    raw: str
    unit: dict

    @classmethod
    def read(cls, raw):
        try:
            unit = yaml.safe_load(raw)
        except (ValueError, yaml.YAMLError):
            unit = None
        return cls(raw, unit if isinstance(unit, dict) else {})

    @property
    def key(self):
        record_id, revision = self.unit.get("id"), self.unit.get("revision")
        if isinstance(record_id, str) and record_id and type(revision) is int:
            return record_id, revision
        return None

    def links(self):
        relations = self.unit.get("relations")
        if isinstance(relations, list):
            for edge in relations:
                if isinstance(edge, dict) and isinstance(edge.get("target"), str):
                    yield edge["target"], edge.get("revision"), str(edge.get("type") or "link")

    def author(self, names):
        contributors = self.unit.get("contributors")
        entries = [c for c in contributors if isinstance(c, dict)] if isinstance(contributors, list) else []
        authors = [c for c in entries if c.get("role") == "author"] or entries[:1]
        labels = []
        for author in authors:
            aid = str(author.get("aid") or "")
            label = author.get("modus") or names.get(aid) or author.get("name") or aid
            labels.append(str(label or ("Operator" if author.get("type") == "human" else "?")))
        return ", ".join(labels) or "—"


class MessageGraph:
    def __init__(self, names):
        self.names = names
        self.messages = []

    def append(self, raw, unit=None):
        self.messages.append(Message(raw, unit) if unit is not None else Message.read(raw))

    def rows(self):
        positions = {msg.key: i for i, msg in enumerate(self.messages) if msg.key}
        rows = []
        for msg in self.messages:
            links = []
            for target, revision, kind in msg.links():
                position = positions.get((target, revision), -1) if type(revision) is int else -1
                links.append(dict(node=position, kind=kind, address=f"{target} · r{revision}"))
            rows.append(dict(
                raw=msg.raw, author=msg.author(self.names), links=links,
                recordId=str(msg.unit.get("id") or ""),
                revision=str(msg.unit.get("revision") or ""),
                topic=str(msg.unit.get("content") or "") if msg.unit.get("type") == "task" else "",
                title=str(msg.unit.get("title") or ""),
                summary=str(msg.unit.get("summary") or ""),
                content=str(msg.unit.get("content") or ""),
            ))
        return rows
