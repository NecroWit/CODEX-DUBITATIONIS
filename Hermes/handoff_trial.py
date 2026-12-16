"""Live two-participant Hermes experiment. Run with local Ollama."""
import yaml

from ollama_client import DEFAULT_MODEL, OllamaClient
from router import Router


AUTHOR = "00000000-0000-7000-8000-000000000001"
REVIEWER = "00000000-0000-7000-8000-000000000002"

AKF_INSTRUCTIONS = """Reply with one YAML AKF v0.2 knowledge unit, no Markdown
code fences or text outside YAML. Use schema_version: '0.2', id, type:
contribution, title, revision: 1, language: en, contributors, summary,
content (use a YAML block scalar), rationale, objections, relations, sources.
Use your assigned AID and modus in contributors. Do not invent sources.
Each rationale or objection entry should have an id and content."""


def run(client):
    router = Router()
    author_inbox = router.register(AUTHOR, "trial-author")
    reviewer_inbox = router.register(REVIEWER, "trial-reviewer")

    author_context = [
        {"role": "system", "content": f"{AKF_INSTRUCTIONS}\nYou are the author. "
         f"Your AID is {AUTHOR}, modus trial-author."},
        {"role": "user", "content": "Create contribution:trial:author with a "
         "proposal for preserving intellectual disagreement in collective memory."},
    ]
    proposal = client.chat(DEFAULT_MODEL, author_context)
    print("AUTHOR:\n" + proposal, flush=True)
    router.send_to_aid(REVIEWER, proposal)

    reviewer_context = [
        {"role": "system", "content": f"{AKF_INSTRUCTIONS}\nYou are the reviewer. "
         f"Your AID is {REVIEWER}, modus trial-reviewer. "
         "Create contribution:trial:review with a substantive objection to the "
         "received contribution. Reference its exact id and revision in relations "
         "using type: related_to."},
        {"role": "user", "content": reviewer_inbox.get_nowait()},
    ]
    review = client.chat(DEFAULT_MODEL, reviewer_context)
    print("\nREVIEWER:\n" + review, flush=True)
    router.send_to_aid(AUTHOR, review)

    received = author_inbox.get_nowait()
    assert received == review
    assert reviewer_context[-1]["content"] == proposal

    # Experiment evaluation only; Hermes neither validates nor transforms AKF.
    source = yaml.safe_load(proposal)
    response = yaml.safe_load(received)
    assert source["id"] == "contribution:trial:author"
    assert response["id"] == "contribution:trial:review"
    assert any(link["target"] == source["id"] and
               link["revision"] == source["revision"]
               for link in response["relations"])
    print("\nPASS: round-trip delivery and explicit reference to the proposal.")


if __name__ == "__main__":
    run(OllamaClient())
