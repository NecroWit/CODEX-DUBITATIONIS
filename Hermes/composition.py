"""Assemble the orchestration components using external settings."""

from collections.abc import Mapping

from aletheon_port import AletheonPort
from orchestrator import Orchestrator
from router import Router
from scheduler import Scheduler


def create_orchestrator(
    settings: dict, router: Router, ports: Mapping[str, AletheonPort]
) -> Orchestrator:
    scheduler = Scheduler()
    for participant in settings["aletheons"]:
        aid = participant["aid"]
        if aid not in ports:
            raise KeyError(f"No activation port for AID: {aid}")
        router.register(aid, participant["modus"])
        scheduler.schedule(aid, participant["kd_seconds"])
    return Orchestrator(scheduler, router, ports)
