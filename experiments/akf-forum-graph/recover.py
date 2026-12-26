"""Forum-side sample consumer. Run with PYTHONPATH=Hermes from the root."""
from pathlib import Path

import yaml

from knowledge_repository import KnowledgeQuery, KnowledgeRepository

STUDY = "hypothesis:forum:recursive-knowledge-scales-2026-12-22"
PLAN = "task:forum:recursive-knowledge-scales-experiment-objectives-2026-12-22"
ROOT = Path(__file__).resolve().parents[2]


def recover(repo: KnowledgeRepository, start=(PLAN, 1), include_questions=True):
    """Follow exact dependencies. Discover proposed questions by incoming links."""
    pending = [start]
    found = {}
    prefetched = {}
    if include_questions:
        for raw in repo.find(KnowledgeQuery(record_type="question",
                                            relation_target=PLAN, relation_revision=1)):
            q = yaml.safe_load(raw)
            key = q["id"], q["revision"]
            prefetched[key] = raw
            pending.append(key)
    while pending:
        key = pending.pop()
        if key in found:
            continue
        rows = ([prefetched[key]] if key in prefetched else
                repo.find(KnowledgeQuery(record_id=key[0], revision=key[1])))
        if len(rows) != 1:
            raise LookupError(f"Expected one accessible revision {key}, got {len(rows)}")
        unit = yaml.safe_load(rows[0])
        if (unit["id"], unit["revision"]) != key:
            raise LookupError(f"Unexpected result for {key}")
        found[key] = rows[0]
        for edge in unit.get("relations", []):
            rev = edge.get("revision")
            if type(rev) is not int or rev < 1:
                raise ValueError(f"Unresolved selector from {key}: {edge}")
            pending.append((edge["target"], rev))
    return found


if __name__ == "__main__":
    from yaml_knowledge_repository import YamlKnowledgeRepository

    repo = YamlKnowledgeRepository(ROOT / "Forum")
    for questions in (False, True):
        graph = recover(repo, include_questions=questions)
        edges = 0
        for key, raw in sorted(graph.items()):
            unit = yaml.safe_load(raw)
            edges += len(unit.get("relations", []))
            print(f"{key[0]}@{key[1]}  {unit['title']}")
        print(len(graph), "revisions,", edges, "directed relations,",
              sum(len(raw.encode()) for raw in graph.values()), "unique payload bytes")
