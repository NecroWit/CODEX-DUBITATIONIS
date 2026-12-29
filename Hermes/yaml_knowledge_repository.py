"""Read AKF files from one authorized local directory using PyYAML."""

from pathlib import Path

import yaml

from knowledge_repository import KnowledgeQuery


class YamlKnowledgeRepository:
    def __init__(self, directory: Path):
        self._directory = Path(directory)

    def find(self, query: KnowledgeQuery) -> list[str]:
        return self.snapshot().find(query)

    @classmethod
    def metadata(cls, unit):
        return cls._identity(unit), cls._entries(unit, "contributors"), cls._entries(unit, "relations")

    def snapshot(self):
        rows = {}
        for path in sorted(self._directory.iterdir()):
            if path.suffix.lower() not in {".yaml", ".yml"}:
                continue
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"Expected an AKF file: {path}")
            try:
                payload = path.read_bytes().decode("utf-8")
                unit = yaml.safe_load(payload)
                key, contributors, relations = self.metadata(unit)
            except (ValueError, yaml.YAMLError) as exc:
                raise ValueError(f"Cannot read AKF {path}: {exc}") from exc
            if key in rows:
                raise ValueError(f"Duplicate AKF identity {key}: {path}")
            rows[key] = (payload, unit, contributors, relations)
        return _Snapshot(rows)

    @staticmethod
    def _identity(unit) -> tuple[str, int]:
        if not isinstance(unit, dict) or str(unit.get("schema_version")) != "0.2":
            raise ValueError("Expected an AKF 0.2 mapping.")
        record_id = unit.get("id")
        revision = unit.get("revision")
        record_type = unit.get("type")
        if (not isinstance(record_id, str) or not record_id.strip()
                or type(revision) is not int or revision < 1
                or not isinstance(record_type, str) or not record_type.strip()):
            raise ValueError("Expected a knowledge ID, positive revision and type.")
        return record_id, revision

    @staticmethod
    def _entries(unit: dict, field: str) -> list[dict]:
        entries = unit.get(field, [])
        if not isinstance(entries, list) or any(not isinstance(item, dict) for item in entries):
            raise ValueError(f"Expected a list of mappings in {field}.")
        return entries

    @staticmethod
    def _matches(query: KnowledgeQuery, unit: dict,
                 contributors: list[dict], relations: list[dict]) -> bool:
        def matches_fields(entry, criteria):
            return all(expected is None or (type(entry.get(field)) is type(expected)
                                            and entry.get(field) == expected)
                       for field, expected in criteria.items())

        if not matches_fields(unit, {
            "id": query.record_id,
            "revision": query.revision,
            "type": query.record_type,
        }):
            return False

        contributor_fields = {
            "aid": query.contributor_aid,
            "role": query.contributor_role,
        }
        if any(value is not None for value in contributor_fields.values()):
            if not any(matches_fields(entry, contributor_fields) for entry in contributors):
                return False

        relation_fields = {
            "target": query.relation_target,
            "type": query.relation_type,
            "revision": query.relation_revision,
        }
        if any(value is not None for value in relation_fields.values()):
            if not any(matches_fields(entry, relation_fields) for entry in relations):
                return False

        return True


class _Snapshot:
    def __init__(self, rows):
        self._rows = rows

    def find(self, query: KnowledgeQuery) -> list[str]:
        return [payload for _, (payload, unit, contributors, relations) in sorted(self._rows.items())
                if YamlKnowledgeRepository._matches(query, unit, contributors, relations)]
