"""Create operator tasks and inspect local trial contributions using AKF v0.2."""

from uuid import uuid4

import yaml


def create_task(content: str) -> str:
    if not content.strip():
        raise ValueError("Task is empty.")
    return yaml.safe_dump(
        {
            "schema_version": "0.2",
            "id": f"task:local:{uuid4()}",
            "type": "task",
            "title": "Forum task",
            "revision": 1,
            "language": "und",
            "status": {"lifecycle": "draft"},
            "contributors": [{"type": "human", "role": "author"}],
            "summary": "Task submitted by the operator.",
            "content": content,
            "rationale": [],
            "objections": [],
            "relations": [],
            "sources": [],
        },
        allow_unicode=True,
        sort_keys=False,
    )


def inspect_result(payload: str, expected_aid: str) -> dict:
    """Inspect basic metadata for the trial; not a full AKF schema validator."""
    unit = yaml.safe_load(payload)
    if not isinstance(unit, dict):
        raise ValueError("The model did not return a YAML mapping.")
    if str(unit.get("schema_version")) != "0.2" or not unit.get("id"):
        raise ValueError("Missing AKF schema version or record ID.")
    if unit.get("type") != "contribution" or type(unit.get("revision")) is not int or unit["revision"] < 1:
        raise ValueError("Expected a contribution with a positive integer revision.")
    if not isinstance(unit.get("content"), str) or not unit["content"].strip():
        raise ValueError("Missing substantive AKF content.")
    contributors = unit.get("contributors", [])
    if not isinstance(contributors, list) or not any(
        isinstance(author, dict) and author.get("aid") == expected_aid
        for author in contributors
    ):
        raise ValueError("The expected trial AID is absent from provenance.")
    return unit


def inspect_relation(original: dict, response: dict) -> None:
    if original["id"] == response["id"]:
        raise ValueError("The two contributions share a record ID.")
    relations = response.get("relations")
    if not isinstance(relations, list) or not any(
        isinstance(relation, dict)
        and relation.get("type") == "related_to"
        and relation.get("target") == original["id"]
        and relation.get("revision") == original.get("revision")
        for relation in relations
    ):
        raise ValueError("Response does not reference the original ID and revision.")
