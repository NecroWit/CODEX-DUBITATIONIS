import tempfile
import unittest
from pathlib import Path

import yaml

from identity_registry import load_registered_participants


AID_A = "01a1e5bc-dd09-710a-a45e-c39fbb3eea4f"
AID_B = "01a1e5cc-ae47-7f1c-86cf-e936ed62a5ae"


def write_registry(root: Path):
    """A minimal fixture with the same registry and identity contract."""
    directory = root / "context/v0.3/agents"
    directory.mkdir(parents=True)
    entries = []
    for aid, agent, modus in ((AID_A, "a", "Мнемон"), (AID_B, "b", "Эволон")):
        path = directory / f"{agent}.yaml"
        path.write_text(yaml.safe_dump({
            "agent_id": agent, "aid": aid, "display_name": modus,
            "records": [{"content": "DO NOT TRANSFER PERSONAL MEMORY"}],
        }, allow_unicode=True), encoding="utf-8")
        entries.append({"agent_id": agent, "aid": aid,
                        "path": path.relative_to(root).as_posix()})
    (directory.parent / "shared.yaml").write_text(
        yaml.safe_dump({"agent_registry": entries}), encoding="utf-8")
    return directory


class IdentityRegistryTests(unittest.TestCase):
    def test_loads_address_and_modus_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_registry(root)
            self.assertEqual(load_registered_participants(root), [
                {"aid": AID_A, "modus": "Мнемон"},
                {"aid": AID_B, "modus": "Эволон"},
            ])

    def test_mismatched_identity_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            agents = write_registry(root)
            path = agents / "b.yaml"
            identity = yaml.safe_load(path.read_text(encoding="utf-8"))
            identity["aid"] = AID_A
            path.write_text(yaml.safe_dump(identity), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "mismatch"):
                load_registered_participants(root)

    def test_duplicate_aid_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            agents = write_registry(root)
            path = agents.parent / "shared.yaml"
            shared = yaml.safe_load(path.read_text(encoding="utf-8"))
            shared["agent_registry"].append(shared["agent_registry"][0])
            path.write_text(yaml.safe_dump(shared), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_registered_participants(root)
