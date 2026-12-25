"""Live, bounded AID delivery trial using the configured local Ollama model."""

from akf import create_task, inspect_relation, inspect_result
from composition import create_local_orchestrator
from ollama_client import OllamaClient
from session_log import configure_logging
from settings import load_forum_settings, load_settings


def main() -> None:
    log_path = configure_logging()
    settings = load_settings()
    settings["forum"]["mode"] = "local_trial"
    settings = load_forum_settings(settings)
    model = settings["ollama"]["model"]
    client = OllamaClient(settings["ollama"]["url"])
    if model not in client.list_models():
        raise RuntimeError(f"Ollama model not installed: {model}")
    participants = settings["aletheons"]
    if len(participants) < 2:
        raise ValueError("At least two distinct registered AIDs are required.")
    aid_a, aid_b = participants[0]["aid"], participants[1]["aid"]
    execution = create_local_orchestrator(settings, client)

    task = create_task(
        "Propose one way that intellectual cooperation can preserve disagreements. "
        "Explain your reasoning and one limitation."
    )
    print(f"Model: {model}\nDelivering task to AID: {aid_a}", flush=True)
    outgoing = execution.deliver_to_aid(aid_a, task)
    print(f"\n--- A: produced AKF ---\n{outgoing}", flush=True)

    print(f"\nDelivering to AID: {aid_b}", flush=True)
    response = execution.deliver_to_aid(aid_b, outgoing)
    print(f"\n--- B: produced AKF ---\n{response}", flush=True)

    inspect_relation(inspect_result(outgoing, aid_a), inspect_result(response, aid_b))
    print(f"\nPASS: AID delivery; basic AKF checks passed. Log: {log_path}")


if __name__ == "__main__":
    main()
