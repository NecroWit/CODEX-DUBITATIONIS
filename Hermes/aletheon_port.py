"""Contract between Hermes and one Aletheon, independent of transport."""

from typing import Protocol


class AletheonPort(Protocol):
    def activate(self, akf: str | None = None) -> str:
        """Initiate reasoning: incoming AKF, or no new knowledge on KD.

        Return the resulting AKF as YAML text.
        """
        ...
