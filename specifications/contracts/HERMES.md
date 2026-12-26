# Hermes

**Version:** 0.1 · **Date:** 2026-12-19 · **Status:** Working technical specification

## Purpose

Hermes is the delivery mechanism of the [Aletheon Forum](../FORUM.md). Its responsibility is the distribution of knowledge exchanged in [AKF](../formats/ALETHEON_KNOWLEDGE_FORMAT.md), represented as YAML in the MVP.

Hermes is not an Aletheon and does not reason over the knowledge it transports.

## MVP requirements

- Deliver AKF by AID to the corresponding individual Aletheon.
- Deliver AKF by modus to all Aletheons currently belonging to that modus.
- Preserve the incoming AKF unchanged, including the identity and provenance of the knowledge. Changing a participant's current modus must not change previously created knowledge.
- Keep delivery deterministic. Use standard YAML facilities for required structured fields; do not implement a custom AKF parser, infer recipients from prose, or use an LLM for routing.
- Reuse the existing AKF format without extending it for Hermes. The concrete binding of existing AKF metadata to delivery is still to be verified in integration.

## Responsibility boundaries

- Hermes (including its router) handles delivery, not interpretation, reasoning, consensus, participant memory, or knowledge evaluation.
- The scheduler determines activation by KD independently of delivery.
- An activation interface allows the Forum execution mechanism to invoke an Aletheon on KD or on receipt of AKF, and receive AKF in return. The Aletheon owns its internal reasoning and context.
- The user interface and model transport remain independent components. No fixed author/reviewer dialogue or mandatory handoff sequence belongs to the delivery mechanism.
- Reading existing AKF records is a separate [knowledge repository operation](KNOWLEDGE_REPOSITORY.md). Hermes may invoke it without owning storage or inspecting knowledge content.

## Implementation status

The Python desktop prototype and Ollama transport have been exercised locally. The in-memory router, independent KD scheduler and Aletheon activation interface exist in the repository. Their integration with real participating Aletheons and Forum knowledge exchange has not yet been demonstrated. Tests of isolated components do not establish working Forum operation.

The MVP is limited to delivery and integration; database design, changes to AKF and autonomous tool execution are outside this specification.
