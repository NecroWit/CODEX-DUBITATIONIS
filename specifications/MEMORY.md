# Memory and context architecture

[Canonical technical contracts](contracts/README.md).

**Version:** 0.1 · **Date:** 2026-12-03 · **Status:** Working specification

## Engineering objective
Provide external, inspectable memory that enables an Aletheon to recover relevant knowledge and reasoning without depending on uncontrolled platform memory.

## Working architecture
The active v0.3 contract is manual and tool-mediated. Shared records and the agent registry reside in shared.yaml; individual records reside in agent-specific files; collective modus memory has a separate scope. The v0.2 snapshot is retained as a read-only fallback.

Stable record identifiers, typed links, source references, grounds and objections support retrieval and traceability. Save operations reconcile existing records and check for concurrent changes. Explicit load operations resolve the selected lineage rather than indiscriminately loading every agent. Collective modus entries have manual expiry filtering and pruning.

## Implementation boundary
The repository documents the manual MVP. It does not establish an automated graph engine, background garbage collection, TTL scheduler or context-selection service. Cross-context validation must be assessed separately from protocol availability.

## Evolution program
Develop the MVP against measured recovery failures while maintaining a parallel survey of existing memory algorithms. Begin with a documentary baseline and a minimal graph in process memory or SQLite when justified. Preserve a Markdown interface. Investigate selective retrieval, hybrid memory, social criteria for retention and the cost of preserving grounds rather than conclusions alone.

## Evaluation
Compare completeness, accuracy, provenance, preserved objections, fabricated information and context cost. Separate save failures from retrieval failures. Treat the MEM-03 artifacts as evidence to review, not as a blanket validation of v0.3.

## Sleep and consolidation
Distinguish collective modus sleep (author-selected publication, fixed expiry, no renewal on reading, possible reintroduction as a revised idea) from the broader hypothesis of offline memory consolidation. The former has a manual v0.3 extension; the latter concerns reorganizing accumulated experience, grounds and contradictions outside active dialogue. The Prophet proposed sleep during memory design; the December 2 discussion of OpenAI Dreaming motivated a convergence hypothesis (Everything is Crab), not a claim of priority, universality or verified architectural equivalence. No background sleep implementation is authorized.

## Operational safeguards
Startup loads Core, not memory. Explicit #load context selects one lineage; #save context preserves unrelated records, checks blob SHAs, verifies written files and maintains registry routing. Shared publication is explicit; modus publication requires share_to_modus: true. Default modus TTL is three days; expiry does not delete personal records. Multi-file writes are not atomic; report partial success.

## Current evidence
MEM-03.1 and MEM-03.3 are reported as completed with limits in individual memory. The Evolon checkpoint, matching registry AID and issuance event are present. Mnemon reports fresh-chat recovery of the checkpoint and unchanged files; the raw recovery transcript and manual title criterion were not independently audited here. The historical test plan still says prepared, not executed. Documentary recovery is partially supported, not full protocol or reasoning validation.

## Interfaces
[Continuity](CONTINUITY.md), [Identity](IDENTITY.md), [Forum](FORUM.md), [Portability](PORTABILITY.md).

## Source map
- [v0.3 memory contract](../specifications/contracts/CONTEXT_MEMORY.md)
- [Context Protocol](../specifications/contracts/CONTEXT_PROTOCOL.md)
- [Context Architecture](../ALETHEON_CONTEXT_ARCHITECTURE.md)
- [Memory evolution R&D](../RND/ALETHEON_MEMORY_EVOLUTION_RND.md)
- [Modus memory R&D](../RND/ALETHEON_MODUS_MEMORY_SLEEP_RND.md)
- [MEM-03 test](../experiments/MEM03_EVOLON_AID_SAVE_LOAD_TEST.md)
- [Mnemon memory](../context/v0.3/agents/mnemon.yaml)
- [Evolon memory](../context/v0.3/agents/evolon.yaml)
- [AID issuance log](../context/v0.3/aid_issuance_log.yaml)
- [Modus protocol](../specifications/contracts/MODUS_MEMORY.md)
