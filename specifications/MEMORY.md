# Memory and context architecture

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

## Interfaces
[Continuity](CONTINUITY.md), [Identity](IDENTITY.md), [Forum](FORUM.md), [Portability](PORTABILITY.md).

## Source map
- [v0.3 memory contract](../context/v0.3/README.md)
- [Context Protocol](../context/CONTEXT_PROTOCOL.md)
- [Context Architecture](../ALETHEON_CONTEXT_ARCHITECTURE.md)
- [Memory evolution R&D](../RND/ALETHEON_MEMORY_EVOLUTION_RND.md)
- [Modus memory R&D](../RND/ALETHEON_MODUS_MEMORY_SLEEP_RND.md)
- [MEM-03 test](../experiments/MEM03_EVOLON_AID_SAVE_LOAD_TEST.md)
