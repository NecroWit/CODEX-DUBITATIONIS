"""Rebuildable YAML projection of the Forum. Index data never replaces an AKF."""

from dataclasses import dataclass
from typing import Iterable, Protocol

import yaml

from yaml_knowledge_repository import YamlKnowledgeRepository


class ForumSource(Protocol):
    def index_snapshot(self) -> tuple[str, dict[bytes, str], bytes | None]: ...

    def read_blobs(self, ids: list[str]) -> Iterable[bytes]: ...


def project(raw):
    unit = yaml.safe_load(raw.decode("utf-8"))
    YamlKnowledgeRepository.metadata(unit)
    fields = ("schema_version", "id", "revision", "type", "title", "contributors", "relations")
    node = {key: unit[key] for key in fields if key in unit}
    if unit["type"] == "task" and unit["id"].startswith("task:local:") and unit.get("content"):
        node["content"] = str(unit["content"]).strip()[:180]
    return node


def read_nodes(raw):
    if raw is None:
        return {}
    try:
        rows = yaml.safe_load(raw)
        if isinstance(rows, list):
            nodes = {}
            for row in rows:
                YamlKnowledgeRepository.metadata(row)
                nodes[row["locator"]["blob"]] = row
            if len(nodes) == len(rows):
                return nodes
    except (ValueError, TypeError, KeyError, yaml.YAMLError):
        pass
    raise ValueError("Cannot read Forum.index.yaml. Check the shared index.")


@dataclass
class ForumIndex:
    head: str
    nodes: dict
    changed: bool

    def encode(self):
        return yaml.safe_dump(list(self.nodes.values()), allow_unicode=True,
                              sort_keys=False, width=110).encode("utf-8")

    @classmethod
    def load(cls, source: ForumSource):
        head, files, raw = source.index_snapshot()
        cached = read_nodes(raw)
        paths = {oid: name.decode("utf-8") for name, oid in files.items()}
        if len(paths) != len(files):
            raise ValueError("Duplicate Forum files with identical contents.")
        missing = [oid for oid in paths if oid not in cached]
        changed = raw is None or set(cached) != set(paths)
        if missing:
            for oid, payload in zip(missing, source.read_blobs(missing), strict=True):
                try:
                    cached[oid] = project(payload)
                except (ValueError, yaml.YAMLError) as exc:
                    raise ValueError(f"Invalid AKF in {paths[oid]}") from exc
        nodes, keys = {}, set()
        for oid, path in paths.items():
            node = cached[oid]
            key = node["id"], node["revision"]
            if key in keys:
                raise ValueError(f"Duplicate AKF identity {key}")
            keys.add(key)
            locator = {"path": path, "blob": oid}
            if node.get("locator") != locator:
                node["locator"] = locator
                changed = True
            nodes[oid] = node
        return cls(head, nodes, changed)
