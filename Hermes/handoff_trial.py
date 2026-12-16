"""Live two-participant Hermes experiment. Run with local Ollama."""
import yaml

from handoff import exchange
from ollama_client import DEFAULT_MODEL, OllamaClient


def run(client):
    proposal, review = exchange(
        client, DEFAULT_MODEL,
        "Propose a way to preserve intellectual disagreement in collective memory.",
        lambda route, payload: print(f"{route}:\n{payload}\n", flush=True),
    )

    # Experiment evaluation only; Hermes neither validates nor transforms AKF.
    source = yaml.safe_load(proposal)
    response = yaml.safe_load(review)
    assert source["id"] == "contribution:trial:author"
    assert response["id"] == "contribution:trial:review"
    assert any(link["target"] == source["id"] and
               link["revision"] == source["revision"]
               for link in response["relations"])
    print("PASS: round-trip delivery and explicit reference to the proposal.")


if __name__ == "__main__":
    run(OllamaClient())
