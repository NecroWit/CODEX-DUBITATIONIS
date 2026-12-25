"""In-process delivery by AID or current modus; payloads are opaque."""

from dataclasses import dataclass
from queue import Empty, Queue

import yaml


@dataclass
class _Recipient:
    modus: str
    inbox: Queue[str]


class Router:
    """Route messages to explicitly registered Aletheons.

    Registration here connects an existing AID to a local inbox; it does
    not issue an identity or modify the project's identity registry.
    """

    def __init__(self):
        self._recipients: dict[str, _Recipient] = {}

    def register(self, aid: str, modus: str) -> Queue[str]:
        if not aid or not modus:
            raise ValueError("AID and modus are required")
        if aid in self._recipients:
            raise ValueError(f"AID already registered: {aid}")
        inbox: Queue[str] = Queue()
        self._recipients[aid] = _Recipient(modus, inbox)
        return inbox

    def register_yaml(self, metadata: str) -> Queue[str]:
        """Read existing identity fields; do not inspect knowledge records."""
        identity = yaml.safe_load(metadata)
        if not isinstance(identity, dict):
            raise ValueError("Expected an identity mapping")
        aid, modus = identity.get("aid"), identity.get("modus")
        if not isinstance(aid, str) or not isinstance(modus, str):
            raise ValueError("Explicit AID and current modus are required")
        return self.register(aid, modus)

    def set_modus(self, aid: str, modus: str) -> None:
        """Change future routing without altering the AID or its inbox."""
        if not modus:
            raise ValueError("Modus is required")
        self._recipients[aid].modus = modus

    def send_to_aid(self, aid: str, payload: str) -> tuple[str, ...]:
        self._recipients[aid].inbox.put(payload)
        return (aid,)

    def send_to_modus(self, modus: str, payload: str) -> tuple[str, ...]:
        recipients = tuple(
            aid for aid, recipient in self._recipients.items()
            if recipient.modus == modus
        )
        if not recipients:
            raise LookupError(f"No registered recipients for modus: {modus}")
        for aid in recipients:
            self._recipients[aid].inbox.put(payload)
        return recipients

    def receive(self, aid: str) -> str | None:
        """Take the next delivery for this AID without blocking."""
        inbox = self._recipients[aid].inbox
        try:
            return inbox.get_nowait()
        except Empty:
            return None
