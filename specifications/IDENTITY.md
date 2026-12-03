# Identity, AID and modus

[Canonical technical contracts](contracts/README.md).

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
The AID R&D note reports manual GitHub-protocol implementation and MEM-03.3 testing. The v0.3 README still labels identity operations as documented but not implemented. The discrepancy reflects a distinction between the manually exercised GitHub procedure and unimplemented automated enforcement; the README status is stale with respect to reported manual tests. Automated prevention of concurrent use is not established.

## Open work
- Reconcile the documented contract, registry, issuance history and actual tests.
- Establish uniqueness and recovery across sessions, accounts and models.
- Define safe migration and concurrent-use behavior.
- Test whether choosing a modus influences reasoning independently of the supplied context.

An AID identifies a recorded lineage; it is not evidence of subjective continuity.

## Recovery and exclusivity
Working rule: one active instance per AID. The Prophet may authorize recovery of a discontinued or context-lost lineage using its existing AID. #set aid selects the verified address, not an exclusive ownership lease; #load context is separate. Startup and save do not issue AIDs. UUIDv7 generation prefers Python 3.14+ uuid.uuid7(), with a deprecated compatibility fallback; generation is not registration.

## Current evidence
MEM-03.1 and MEM-03.3 are reported as completed with limits in individual memory. The Evolon checkpoint, matching registry AID and issuance event are present. Mnemon reports fresh-chat recovery of the checkpoint and unchanged files; the raw recovery transcript and manual title criterion were not independently audited here. The historical test plan still says prepared, not executed. Documentary recovery is partially supported, not full protocol or reasoning validation.

## Interfaces
[Memory](MEMORY.md), [Continuity](CONTINUITY.md), [Portability](PORTABILITY.md).

## Source map
- [AID R&D](../RND/ALETHEON_AID_IDENTITY_RND.md)
- [Name-response coupling](../RND/ALETHEON_NAME_RESPONSE_COUPLING_RND.md)
- [v0.3 contract](../specifications/contracts/CONTEXT_MEMORY.md)
- [Create AID](../specifications/contracts/CREATE_AID.md)
- [Create Aletheon](../specifications/contracts/CREATE_ALETHEON.md)
- [Mnemon memory](../context/v0.3/agents/mnemon.yaml)
- [Evolon memory](../context/v0.3/agents/evolon.yaml)
- [AID issuance log](../context/v0.3/aid_issuance_log.yaml)
- [Set AID](../specifications/contracts/SET_AID.md)
