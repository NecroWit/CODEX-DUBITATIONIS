"""Coordinate activation without owning Aletheon state or knowledge."""

from collections.abc import Mapping
from hashlib import sha256
import logging
from time import monotonic

from aletheon_port import AletheonPort
from router import Router
from scheduler import Scheduler

logger = logging.getLogger(__name__)


class Orchestrator:
    def __init__(
        self,
        scheduler: Scheduler,
        router: Router,
        ports: Mapping[str, AletheonPort],
    ):
        self._scheduler = scheduler
        self._router = router
        self._ports = ports

    def has_port(self, aid: str) -> bool:
        """Whether an activation method is configured; not a connectivity check."""
        return aid in self._ports

    def activate_due(self) -> dict[str, str]:
        return {aid: self._activate(aid, None) for aid in self._scheduler.due()}

    def activate_received(self, aid: str) -> str | None:
        """Activate one recipient with its next queued AKF, if available."""
        self._ports[aid]  # Verify the port exists before consuming the delivery.
        akf = self._router.receive(aid)
        if akf is None:
            return None
        return self._activate(aid, akf)

    def deliver_to_aid(self, aid: str, akf: str) -> str:
        """Deliver and activate one AID for a bounded manual exchange."""
        self._ports[aid]
        recipients = self._router.send_to_aid(aid, akf)
        logger.info("Delivery accepted by router: AID=%s recipients=%s", aid, recipients)
        result = self.activate_received(aid)
        if result is None:
            raise RuntimeError(f"No delivery available for AID {aid}")
        return result

    def _activate(self, aid: str, akf: str | None) -> str:
        started = monotonic()
        if akf is None:
            logger.info("Activation start: AID=%s trigger=KD", aid)
        else:
            payload = akf.encode("utf-8")
            logger.info("Activation start: AID=%s trigger=AKF bytes=%d sha256=%s\n%s",
                        aid, len(payload), sha256(payload).hexdigest(), akf)
        try:
            result = self._ports[aid].activate(akf)
        except Exception:
            logger.exception("Activation failed: AID=%s elapsed=%.3fs", aid, monotonic() - started)
            raise
        payload = result.encode("utf-8")
        logger.info("Activation result: AID=%s elapsed=%.3fs bytes=%d sha256=%s\n%s",
                    aid, monotonic() - started, len(payload), sha256(payload).hexdigest(), result)
        return result
