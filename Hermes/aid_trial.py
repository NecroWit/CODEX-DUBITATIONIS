"""Live, bounded AID delivery trial using the configured local Ollama model."""

import yaml

from ollama_aletheon import OllamaAletheon
from ollama_client import OllamaClient
from orchestrator import Orchestrator
from router import Router
from scheduler import Scheduler
from settings import load_settings


# Trial-local identifiers only; they are not registered production AIDs.
AID_A = "00000000-0000-7000-8000-000000000001"
AID_B = "00000000-0000-7000-8000-000000000002"


def system_prompt(aid: str, record_id: str) -> str:
    return f"""You are an independently reasoning test Aletheon.
Your temporary trial AID is {aid}. You have no inherited individual memory.
Distinguish knowledge, inference and hypothesis. Give reasons and preserve
disagreement; neither agreement nor disagreement is required on its own.
Reply with a single AKF YAML knowledge unit, without Markdown fences.
Use schema_version: "0.2", id: {record_id}, type: contribution, a title,
revision: 1, language: en, status, contributors (type: aletheon, aid: "{aid}",
role: author), summary, content as a YAML block scalar, and relations.
If you receive an AKF unit, examine its claim and grounds independently.
Reference its ID and revision in a related_to relation. Do not copy its ID
or claim to have originated its knowledge. Keep the response concise."""


def inspect_result(payload: str, expected_aid: str) -> dict:
    """Check basic AKF metadata in the trial, not in the delivery mechanism."""
    unit = yaml.safe_load(payload)
    if not isinstance(unit, dict):
        raise ValueError("The model did not return a YAML mapping.")
    if str(unit.get("schema_version")) != "0.2" or not unit.get("id"):
        raise ValueError("Missing AKF schema version or record ID.")
    if not isinstance(unit.get("content"), str) or not unit["content"].strip():
        raise ValueError("Missing substantive AKF content.")
    contributors = unit.get("contributors", [])
    if not isinstance(contributors, list) or not any(
        isinstance(author, dict) and author.get("aid") == expected_aid
        for author in contributors
    ):
        raise ValueError("The expected trial AID is absent from provenance.")
    return unit


def main() -> None:
    settings = load_settings()["ollama"]
    client = OllamaClient(settings["url"])
    model = settings["model"]
    if model not in client.list_models():
        raise RuntimeError(f"Ollama model not installed: {model}")

    a = OllamaAletheon(
        client,
        model,
        system_prompt(AID_A, "contribution:trial:aid:a"),
        "Propose one way that intellectual cooperation can preserve disagreements. "
        "Explain your reasoning and one limitation.",
    )
    b = OllamaAletheon(
        client,
        model,
        system_prompt(AID_B, "contribution:trial:aid:b"),
        "Reflect on intellectual cooperation.",
    )
    router = Router()
    router.register(AID_A, "trial")
    router.register(AID_B, "trial")
    scheduler = Scheduler()
    execution = Orchestrator(scheduler, router, {AID_A: a, AID_B: b})

    print(f"Model: {model}\nKD: {AID_A}", flush=True)
    scheduler.schedule(AID_A, 0)
    outgoing = execution.activate_due()[AID_A]
    print(f"\n--- A: produced AKF ---\n{outgoing}", flush=True)

    print(f"\nDelivering to AID: {AID_B}", flush=True)
    if router.send_to_aid(AID_B, outgoing) != (AID_B,):
        raise RuntimeError("Unexpected delivery target.")
    incoming_result = execution.activate_received(AID_B)
    if incoming_result is None:
        raise RuntimeError("The recipient did not receive the message.")
    print(f"\n--- B: produced AKF ---\n{incoming_result}", flush=True)

    original = inspect_result(outgoing, AID_A)
    response = inspect_result(incoming_result, AID_B)
    if original["id"] == response["id"]:
        raise ValueError("The two contributions share a record ID.")
    if not any(
        isinstance(relation, dict)
        and relation.get("target") == original["id"]
        for relation in response.get("relations", [])
    ):
        raise ValueError("B's response does not reference A's contribution.")
    print("\nPASS: AID delivery and separate model activations; basic AKF checks passed.")


if __name__ == "__main__":
    main()
