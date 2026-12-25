"""Coordinate activation without owning Aletheon state or knowledge."""

from collections.abc import Mapping

from aletheon_port import AletheonPort
from router import Router
from scheduler import Scheduler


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

    def activate_due(self) -> dict[str, str]:
        return {
            aid: self._ports[aid].activate()
            for aid in self._scheduler.due()
        }

    def activate_received(self, aid: str) -> str | None:
        """Activate one recipient with its next queued AKF, if available."""
        port = self._ports[aid]
        akf = self._router.receive(aid)
        if akf is None:
            return None
        return port.activate(akf)
