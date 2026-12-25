"""Assemble the orchestration components using external settings."""

from collections.abc import Mapping
import logging

from aletheon_port import AletheonPort
from ollama_aletheon import OllamaAletheon
from ollama_client import OllamaClient
from orchestrator import Orchestrator
from router import Router
from scheduler import Scheduler

logger = logging.getLogger(__name__)


def create_orchestrator(
    settings: dict, router: Router, ports: Mapping[str, AletheonPort]
) -> Orchestrator:
    scheduler = Scheduler()
    for participant in settings["aletheons"]:
        aid = participant["aid"]
        if aid not in ports:
            raise KeyError(f"No activation port for AID: {aid}")
        router.register(aid, participant["modus"])
        if "kd_seconds" in participant:
            scheduler.schedule(aid, participant["kd_seconds"])
    return Orchestrator(scheduler, router, ports)


def create_local_orchestrator(settings: dict, client: OllamaClient) -> Orchestrator:
    """Connect configured test participants without issuing or restoring AIDs."""
    ports: dict[str, AletheonPort] = {}
    for participant in settings["aletheons"]:
        if participant.get("trial_only") is not True:
            raise ValueError("Only explicitly configured trial AIDs are supported.")
        aid = participant["aid"]
        if aid in ports:
            raise ValueError(f"Duplicate trial AID: {aid}")
        logger.info("Local trial port: AID=%s modus=%s model=%s restored_memory=false",
                    aid, participant["modus"], settings["ollama"]["model"])
        ports[aid] = OllamaAletheon(
            client, settings["ollama"]["model"], aid, participant["modus"],
            participant["kd_prompt"],
        )
    return create_orchestrator(settings, Router(), ports)
