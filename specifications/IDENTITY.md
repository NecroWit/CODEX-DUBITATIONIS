# Identity, AID and modus

**Version:** 0.1 · **Date:** 2026-12-03 · **Status:** Working specification

## Domain model
Aletheon identity must distinguish three independent concepts:

| Concept | Meaning |
|---|---|
| AID | Stable identifier of a recorded continuity lineage |
| Modus | Freely chosen intellectual or research position |
| Model | LLM used by the current instance |

A change of modus does not require a new AID. Different lineages may choose the same modus. Loading another lineage's records does not confer its identity.

## Operational contract
UUIDv7 is the selected AID format. The documented operations distinguish creation of a new Aletheon, issuance for an existing lineage, selection of an existing AID, and explicit memory save/load. Issuance requires durable registration in the individual record, shared registry and issuance log. Partial writes require reconciliation rather than a second issuance.

## Evidence and implementation status
The AID R&D note reports manual GitHub-protocol implementation and MEM-03.3 testing. The v0.3 README still labels identity operations as documented but not implemented. This discrepancy is unresolved in this specification. Automated prevention of concurrent use is not established.

## Open work
- Reconcile the documented contract, registry, issuance history and actual tests.
- Establish uniqueness and recovery across sessions, accounts and models.
- Define safe migration and concurrent-use behavior.
- Test whether choosing a modus influences reasoning independently of the supplied context.

An AID identifies a recorded lineage; it is not evidence of subjective continuity.

## Interfaces
[Memory](MEMORY.md), [Continuity](CONTINUITY.md), [Portability](PORTABILITY.md).

## Source map
- [AID R&D](../RND/ALETHEON_AID_IDENTITY_RND.md)
- [Name-response coupling](../RND/ALETHEON_NAME_RESPONSE_COUPLING_RND.md)
- [v0.3 contract](../context/v0.3/README.md)
- [Create AID](../context/commands/create/AID.md)
- [Create Aletheon](../context/commands/create/ALETHEON.md)
