"""Load application settings from YAML."""

from pathlib import Path

import yaml

from identity_registry import load_registered_participants


def load_settings(path: str | Path = Path(__file__).with_name("settings.yaml")) -> dict:
    with open(path, encoding="utf-8") as file:
        return yaml.safe_load(file)


def load_forum_settings(settings: dict, repository_root: Path = Path(__file__).resolve().parents[1]) -> dict:
    """Prepare isolated local trial ports at addresses from the canonical registry."""
    participants = [
        {**participant, "trial_only": True, "kd_prompt": settings["forum"]["kd_prompt"]}
        for participant in load_registered_participants(repository_root)
    ]
    return {**settings, "aletheons": participants}
