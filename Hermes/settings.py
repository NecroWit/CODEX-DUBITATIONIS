"""Load application settings from YAML."""

from pathlib import Path

import yaml


def load_settings(path: str | Path = Path(__file__).with_name("settings.yaml")) -> dict:
    with open(path, encoding="utf-8") as file:
        return yaml.safe_load(file)
