"""One bounded handoff between two independent local model contexts."""

from hermes import Hermes

AUTHOR = "00000000-0000-7000-8000-000000000001"
REVIEWER = "00000000-0000-7000-8000-000000000002"

AKF_INSTRUCTIONS = """Reply with one YAML AKF v0.2 knowledge unit, no Markdown
code fences or text outside YAML. Use schema_version: '0.2', id, type:
contribution, title, revision: 1, language, contributors, summary,
content (use a YAML block scalar), rationale, objections, relations, sources.
Use your assigned AID and modus in contributors. Do not invent sources.
Each rationale or objection entry should have an id and content."""


def exchange(client, model, task, report):
    """Run a user-selected task through two test participants.

    The workflow selects the recipients; the router forwards raw model
    responses. No knowledge is evaluated or rewritten here.
    """
    hermes = Hermes(client)
    hermes.register(
        AUTHOR, "trial-author", model,
        f"{AKF_INSTRUCTIONS}\nYou are the author. "
        f"Your AID is {AUTHOR}, modus trial-author. "
        "Use id contribution:trial:author.",
    )
    hermes.register(
        REVIEWER, "trial-reviewer", model,
        f"{AKF_INSTRUCTIONS}\nYou are the reviewer. "
        f"Your AID is {REVIEWER}, modus trial-reviewer. "
        "Create contribution:trial:review with a substantive objection to the "
        "received contribution. Reference its exact id and revision in relations "
        "using type: related_to.",
    )

    proposal = hermes.ask(AUTHOR, task)
    hermes.send_to_aid(REVIEWER, proposal)
    report("Author → Reviewer", proposal)

    review = hermes.ask(REVIEWER, hermes.receive(REVIEWER))
    hermes.send_to_aid(AUTHOR, review)
    delivered = hermes.receive(AUTHOR)
    report("Reviewer → Author", delivered)
    return proposal, delivered
