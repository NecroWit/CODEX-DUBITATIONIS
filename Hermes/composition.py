"""Assemble the orchestration components using external settings."""

from collections.abc import Callable, Mapping
import logging

from aletheon_port import AletheonPort
from chrome_aletheon import ChromeAletheon
from http_aletheon import HttpAletheon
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


def create_external_orchestrator(
    settings: dict, chrome_exchange: Callable[[str, str, str | None], str] | None = None
) -> Orchestrator:
    """Bind known AIDs to external activation ports without contacting them."""
    participants = {p["aid"]: p for p in settings["aletheons"]}
    bindings = settings["forum"]["bindings"]
    ports: dict[str, AletheonPort] = {}
    for aid, binding in bindings.items():
        if aid not in participants:
            raise ValueError(f"Activation binding for unregistered AID: {aid}")
        adapter = binding.get("adapter", "http")
        if adapter == "chrome":
            if chrome_exchange is None:
                raise ValueError("Chrome handoff is unavailable.")
            ports[aid] = ChromeAletheon(aid, binding["url"], chrome_exchange)
        elif adapter == "http":
            ports[aid] = HttpAletheon(
                aid, binding["url"], settings["forum"]["timeout_seconds"],
                binding.get("token_env"),
            )
        else:
            raise ValueError(f"Unknown activation adapter: {adapter}")
    # An identity in the registry is not necessarily a reachable execution target.
    bound = [p for p in participants.values() if p["aid"] in ports]
    return create_orchestrator({**settings, "aletheons": bound}, Router(), ports)
