"""Read the registered AID and display metadata from the local v0.3 registry."""

from pathlib import Path
from uuid import UUID

import yaml


def load_registered_participants(repository_root: Path) -> list[dict]:
    root = repository_root.resolve()
    registry_path = root / "context/v0.3/shared.yaml"
    registry = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    if not isinstance(registry, dict) or not isinstance(registry.get("agent_registry"), list):
        raise ValueError("Invalid AID registry.")
    participants = []
    seen_aids = set()
    seen_agents = set()

    for entry in registry["agent_registry"]:
        if not isinstance(entry, dict):
            raise ValueError("Invalid AID registry entry.")
        aid = entry["aid"]
        agent_id = entry["agent_id"]
        if not isinstance(aid, str) or UUID(aid).version != 7:
            raise ValueError(f"Invalid registered UUIDv7: {aid}")
        if aid in seen_aids or agent_id in seen_agents:
            raise ValueError(f"Duplicate registry identity: {aid}")
        path = (root / entry["path"]).resolve()
        if not path.is_relative_to(root / "context/v0.3/agents"):
            raise ValueError(f"Invalid individual identity path: {path}")

        identity = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(identity, dict) or identity.get("aid") != aid or identity.get("agent_id") != agent_id:
            raise ValueError(f"Registry identity mismatch: {aid}")
        # display_name is the current modus in the v0.3 identity contract.
        # Never infer modus_id and never pass records into model context.
        modus = identity["display_name"]
        if not isinstance(modus, str) or not modus.strip():
            raise ValueError(f"Missing display name: {aid}")
        participants.append({"aid": aid, "modus": modus})
        seen_aids.add(aid)
        seen_agents.add(agent_id)

    return participants
