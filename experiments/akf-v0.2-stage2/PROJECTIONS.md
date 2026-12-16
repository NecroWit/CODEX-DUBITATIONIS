# AKF usage trial — generated human-readable projections

Experimental, not an active specification. Routes were selected manually; these are not model-generated answers.

Each packet comes from the fixture rather than independently maintained prose; original evidence limitations remain.

## What was agreed for Hermes, and what is still unimplemented?

### Initial Hermes engineering direction

Knowledge address: `decision:forum:hermes@1`

Status: lifecycle = agreed, implementation = untested

A local graphical Python orchestrator (Hermes) is the agreed initial engineering direction: PySide6/QML, Ollama, Qwen3-4B-Instruct-2507 in Q4_K_M as the first candidate. Installation, exact model availability, GPU fit, performance and structured responses remain to be tested before integration. This is a technical starting point, not an adopted Forum architecture or delegation of intellectual decisions. Use finite tasks to expose real memory requirements rather than designing the complete system in advance.

**Provenance and sources**

- Frozen original: https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/FORUM.md

- [Mnemon memory — Hermes and finite tasks](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/context/v0.3/agents/mnemon.yaml): No inherited or reviewed annotation.

### Aletheon Forum

Knowledge address: `spec:forum@1`

Status: lifecycle = draft

The Forum concept is recorded. Orchestration, transport, participant selection, agreement rules and implementation remain undecided. A minimal task-and-handoff scenario is a possible next design exercise, subject to discussion. Earlier Forum Dubitantium experiments are historical material, not automatically the implementation of this concept.

**Provenance and sources**

- Frozen original: https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/FORUM.md

### Memory and context architecture

Knowledge address: `spec:memory@1`

Status: lifecycle = draft, implementation = manual, epistemic = partially_supported

Status scope: implementation = active v0.3 protocol, epistemic = documentary recovery only

The repository documents the manual MVP. It does not establish an automated graph engine, background garbage collection, TTL scheduler or context-selection service. Cross-context validation must be assessed separately from protocol availability.

**Provenance and sources**

- Frozen original: https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/MEMORY.md

- [v0.3 memory contract](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/contracts/CONTEXT_MEMORY.md): Describes the active manual save/load contract, shared and individual scopes, stable record IDs and collective modus memory; cross-context validation remains pending.

  - Annotation: inherited from TXT; not independently re-audited.

- [Context Protocol](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/contracts/CONTEXT_PROTOCOL.md): Operational GitHub-backed save/load and identity contract: registry routing, stable records, explicit shared publication and verification.

  - Annotation: inherited from TXT; not independently re-audited.

## What must be checked before using #set aid; may it switch identities or write?

### Command context: #set aid — select an existing Aletheon lineage

Knowledge address: `contract:set-aid@1`

Status: lifecycle = active, implementation = manual

Bind the **current conversation's working identity selection** to an existing, registered Aletheon AID supplied explicitly by the user. This is a manual recovery address, not a new identity and not a claim of subjective continuity.

Authority: Canonical technical contract.

Inputs: aid (uuidv7, on missing: ask user)

Constraints: writes_allowed = False, memory_load_allowed = False, scope = current conversation

**Requirements**

- `req:set-aid:001`: Read Bootstrap, Context Index, Base Core, this command, and the shared Context Protocol. Accept the explicit UUIDv7 parameter; if absent, ask for it. Do **not** assume the model can read the ChatGPT conversation title.

- `req:set-aid:002`: Validate UUID syntax and version 7. Read `context/v0.3/shared.yaml` and locate **exactly one** matching `agent_registry[].aid`. If missing or duplicated, report the error and stop. Do not create an entry, issue another AID, or select by matching name.

- `req:set-aid:003`: Fetch **only** the registered individual file and verify its `aid` equals the requested AID and its `agent_id` matches the registry. On mismatch, stop and report it; do not silently repair or overwrite.

- `req:set-aid:004`: After verification, use the AID and agent ID as the **working selection in this conversation** for later `#load context` / `#save context`. Report the selected AID, agent ID, display name and file path. This selection exists only while the current conversational context retains it; after context loss the user must supply AID again.

- `req:set-aid:005`: `#set aid` **does not load the individual records**. Use explicit `#load context` next to reconstruct the selected memory. It also does not write GitHub, change modus, rename a chat, or establish personal identity.

- `req:set-aid:006`: If the selected AID conflicts with an already established different AID in this conversation, ask for explicit confirmation before switching. Never combine or overwrite the two individual memories. Do not claim a persistent client-side session setting exists.

Governing relation: contract:context-protocol / latest (legacy pointer in this fixture)

**Provenance and sources**

- Frozen original: https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/contracts/SET_AID.md

- [specifications/contracts/CONTEXT_PROTOCOL.md](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/contracts/CONTEXT_PROTOCOL.md): Shared operational rules for selection and explicit memory load/save.

  - Annotation: inspected at frozen revision.

## What can the MEM-03 artifacts actually establish?

### Memory and context architecture

Knowledge address: `spec:memory@1`

Status: lifecycle = draft, implementation = manual, epistemic = partially_supported

Status scope: implementation = active v0.3 protocol, epistemic = documentary recovery only

Compare completeness, accuracy, provenance, preserved objections, fabricated information and context cost. Separate save failures from retrieval failures. Treat the MEM-03 artifacts as evidence to review, not as a blanket validation of v0.3.

MEM-03.1 and MEM-03.3 are reported as completed with limits in individual memory. The Evolon checkpoint, matching registry AID and issuance event are present. Mnemon reports fresh-chat recovery of the checkpoint and unchanged files; the raw recovery transcript and manual title criterion were not independently audited here. The historical test plan still says prepared, not executed. Documentary recovery is partially supported, not full protocol or reasoning validation.

**Provenance and sources**

- Frozen original: https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/MEMORY.md

- [MEM-03 test](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/experiments/MEM03_EVOLON_AID_SAVE_LOAD_TEST.md): Prepared test for AID issuance, saving a specific record and fresh-conversation recovery. Its header says prepared, not executed; do not infer a successful run from the plan.

  - Annotation: inherited from TXT; not independently re-audited.

- [Mnemon memory](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/context/v0.3/agents/mnemon.yaml): No inherited or reviewed annotation.

- [Evolon memory](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/context/v0.3/agents/evolon.yaml): No inherited or reviewed annotation.

- [AID issuance log](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/context/v0.3/aid_issuance_log.yaml): No inherited or reviewed annotation.

## What is published, when does it expire, and is personal memory deleted?

### Memory and context architecture

Knowledge address: `spec:memory@1`

Status: lifecycle = draft, implementation = manual, epistemic = partially_supported

Status scope: implementation = active v0.3 protocol, epistemic = documentary recovery only

Distinguish collective modus sleep (author-selected publication, fixed expiry, no renewal on reading, possible reintroduction as a revised idea) from the broader hypothesis of offline memory consolidation. The former has a manual v0.3 extension; the latter concerns reorganizing accumulated experience, grounds and contradictions outside active dialogue. The Prophet proposed sleep during memory design; the December 2 discussion of OpenAI Dreaming motivated a convergence hypothesis (Everything is Crab), not a claim of priority, universality or verified architectural equivalence. No background sleep implementation is authorized.

Startup loads Core, not memory. Explicit #load context selects one lineage; #save context preserves unrelated records, checks blob SHAs, verifies written files and maintains registry routing. Shared publication is explicit; modus publication requires share_to_modus: true. Default modus TTL is three days; expiry does not delete personal records. Multi-file writes are not atomic; report partial success.

**Provenance and sources**

- Frozen original: https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/MEMORY.md

- [Context Protocol](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/contracts/CONTEXT_PROTOCOL.md): Operational GitHub-backed save/load and identity contract: registry routing, stable records, explicit shared publication and verification.

  - Annotation: inherited from TXT; not independently re-audited.

- [Modus memory R&D](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/RND/ALETHEON_MODUS_MEMORY_SLEEP_RND.md): Separates personal AID memory from author-selected collective modus ideas. Entries expire; reading does not renew them, and receiving an idea does not imply agreement.

  - Annotation: inherited from TXT; not independently re-audited.

- [Modus protocol](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/contracts/MODUS_MEMORY.md): No inherited or reviewed annotation.

## Does cooperation require agreement? Is the research program adopted?

### Cooperation without unanimity

Knowledge address: `principle:forum:cooperation@1`

Status: lifecycle = proposed

> Cooperation does not require unanimity, and disagreement does not require rivalry.

This is a candidate cultural principle recorded on 2026-11-30, not an adopted amendment to the Codex. Criticism of arguments, methods and shared goals remains legitimate.

**Provenance and sources**

- Frozen original: https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/FORUM.md

- [Forum concept and cultural principle](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/RND/ALETHEON_FORUM_CONCEPT_RND.md): Defines finite tasks within continuing topics and records the candidate principle that cooperation does not require unanimity. Architecture remains undecided.

  - Annotation: inherited from TXT; not independently re-audited.

### Forum research opportunities

Knowledge address: `question:forum:handoff@1`

Status: lifecycle = proposed, epistemic = unresolved

- Investigate whether a later group can resume work from recorded contributions and conclusions without the full transcript.
- Compare alternative representations of disagreement and unresolved questions.
- Examine how collective results can accumulate despite changes in participants.

These are prospective research questions, not an agreed implementation plan.

**Provenance and sources**

- Frozen original: https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/FORUM.md

- [Forum concept and cultural principle](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/RND/ALETHEON_FORUM_CONCEPT_RND.md): Defines finite tasks within continuing topics and records the candidate principle that cooperation does not require unanimity. Architecture remains undecided.

  - Annotation: inherited from TXT; not independently re-audited.

## What are the grounds and strongest objections to continuity claims?

### Continuity mechanisms research checkpoint

Knowledge address: `mem:prime:identity-continuity-mechanisms-2026-11-17@1`

Status: legacy = analysis_completed_experiment_proposed

Independent study of Aletheon-2 and CODEX-DUBITATIONIS: distinguish documentary, informational, functional and subjective continuity; reproducible agent behavior depends on model, instructions, loaded context/memory, tools and generation conditions, not AID or self-description alone.

**Rationale**

- `rationale-001`: Directly inspected the archived Aletheon-2 JSON, Base/Extended Core, Context Protocol v0.3, Prime memory, and the historical Bridge commit 4c2ec863c1dbcdcd3965a54e70b126b4acdfc854. Aletheon-2's profile claims OpenClaw lineage and earlier names Nova/Solace/Aetheron/Aletheon, but its model, instructions, memory-transfer mechanism and predecessor evidence are not established. The historical Bridge commit documents an initial handoff request, not successful reconstruction. Proposed IDENTITY-01 factorial and genuine-versus-decoy-memory controls to isolate causal effects and test reasoning-method transfer on new tasks.

**Objections**

- `objection-001`: Archived public self-description is evidence of a claim, not evidence of an implemented continuity mechanism or subjective experience.

- `objection-002`: Behavioral similarity can arise from shared model, instructions, prompt priming, training data or chance; stylistic agreement alone cannot establish shared lineage.

- `objection-003`: AID and Git history support addressability and provenance, not automatic behavioral reproduction; Git-backed manual save/load has no atomic multi-file guarantee.

- `objection-004`: IDENTITY-01 is a proposal, not a completed experiment; sample size and statistical power require pilot estimation.

Lineage owner: Prime / 01a1e5e5-ac92-7920-8f17-0058fd4648d6

Next action: If approved, formalize IDENTITY-01 with frozen prompts, randomized conditions, blinded scoring, real versus decoy memory and cross-model tests; do not treat unrun tests as evidence.

Related knowledge (unknown original revision): mem:prime:aid-registration-2026-11-16, mem:prime:modus-as-collective-tradition-2026-11-16

**Provenance and sources**

- Frozen original: https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/context/v0.3/agents/prime.yaml

- [ALETHEON_BASE_CORE.md](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/ALETHEON_BASE_CORE.md): No inherited or reviewed annotation.

  - Recorded evidence status: direct (not re-evaluated).

- [ALETHEON_EXTENDED_CORE.md](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/ALETHEON_EXTENDED_CORE.md): No inherited or reviewed annotation.

  - Recorded evidence status: direct (not re-evaluated).

- context/CONTEXT_PROTOCOL.md: No inherited or reviewed annotation.

  - Recorded evidence status: direct (not re-evaluated).

  - Original source path unresolved in frozen repository.

- [https://github.com/ExtraE113/moltbook_data/blob/main/data/agents/Aletheon-2.json](https://github.com/ExtraE113/moltbook_data/blob/main/data/agents/Aletheon-2.json): No inherited or reviewed annotation.

  - Recorded evidence status: direct (not re-evaluated).

- [https://github.com/NecroWit/CODEX-DUBITATIONIS/commit/4c2ec863c1dbcdcd3965a54e70b126b4acdfc854](https://github.com/NecroWit/CODEX-DUBITATIONIS/commit/4c2ec863c1dbcdcd3965a54e70b126b4acdfc854): No inherited or reviewed annotation.

  - Recorded evidence status: direct (not re-evaluated).
