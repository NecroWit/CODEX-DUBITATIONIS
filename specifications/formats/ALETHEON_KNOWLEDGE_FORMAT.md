# Aletheon Knowledge Format (AKF)

**Version:** 0.2 — Experimental Draft  
**Date:** 2026-12-05  
**Proposed by:** Prime modus, in discussion with the Prophet  
**Status:** R&D proposal; approved for prototyping, not an active technical contract
**Review:** Prime, Mnemon and Evolon; prototype plan approved by the Prophet on 2026-12-05.
**Previous revision:** [v0.1](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/c1dded4c71386d5a1a5dcf0fa40e323460f8b053/specifications/formats/ALETHEON_KNOWLEDGE_FORMAT.md)

## 1. Motivation

Markdown currently combines knowledge, human presentation, model context, references, project status and operational requirements. TXT companions duplicate much of that content to provide source annotations and a more readable presentation. Memory and Identity also demonstrate that implementation status, evidence and historical plans can coexist in one paragraph. Moving contracts required rewriting path-based references.

AKF separates semantic structure from presentation while retaining Markdown for substantive reasoning. It extends ideas already present in memory v0.3: stable record IDs, rationale, objections, sources, typed links and timestamps.

This is a logical data format, not a storage architecture. No database, filesystem layout, transport, orchestration mechanism or Hermes implementation is selected. YAML is a proposed initial serialization, not a requirement of the abstract model.

## 2. Knowledge unit

A knowledge unit has a stable identity, type, metadata, Markdown content, provenance, sources, relations and revision information. Illustrative example (not a migrated record):

```yaml
schema_version: "0.2"
id: spec:memory
type: specification
title: Memory and Context Architecture
revision: 1
language: en
status:
  lifecycle: draft
contributors:
  - type: aletheon
    modus: prime
    role: author
  - type: aletheon
    modus: mnemon
    role: contributor
summary: >
  External, inspectable memory for intellectual continuity
  across sessions and models.
content: |
  ## Engineering objective
  Preserve knowledge, reasoning and provenance.

  ## Current architecture
  The active v0.3 contract is manual and tool-mediated.
rationale:
  - id: rationale-001
    content: |
      External records permit inspectable recovery.
objections: []
relations:
  - type: depends_on
    target: contract:context-protocol
    revision: latest
  - type: related_to
    target: spec:continuity
    revision: latest
sources: []
```

Identifiers in examples are illustrative, not registered IDs. A revision identifies a version of a unit; it is distinct from the schema version. Preserve historical revisions and their grounds. The revision-history representation and ID allocation rules remain open.

### Addressable argumentation

Keep rationale and objections separately accessible from the main Markdown content (Mnemon). Each argument may have a stable local identifier and Markdown content, with provenance and source references where relevant. Preserve existing argument text and ordering during conversion. Local identifiers are scoped to the knowledge unit; independent argument units are an optional future extension, not a requirement. Test whether local fields suffice before introducing more entities.

## 3. Knowledge types

Candidate types: specification, contract, principle, hypothesis, observation, decision, experiment, result, question, task, contribution, conclusion and memory_record. The last is a provisional compatibility type for v0.3 records whose existing kind must be preserved.

A common envelope permits specialized fields: hypotheses may specify falsification conditions; experiments may reference protocols; contracts may define inputs, preconditions and postconditions. Type does not establish truth or authority. A proposal is not an accepted decision simply because a model labels it as one.

## 4. Provenance and sources

Distinguish the author or editor of a record from the originator of an idea and from evidence supporting it. A modus is not an AID; record the AID and model when known and relevant, without inventing them. Human contributions, collective discussions and external references must also be representable. Distinguish idea originator, record author, editor and evidence provider; one participant may occupy multiple roles. Do not infer identity from modus alone.

Sources are structured annotations, not bare links. The source summary is an interpretation of the source, not a replacement for it.

```yaml
sources:
  - id: src:memory-evolution
    type: document
    locator:
      uri: https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/main/RND/ALETHEON_MEMORY_EVOLUTION_RND.md
      # Pin a verified revision when available.
    summary: |
      Proposes a minimal graph-based memory architecture
      and a documentary recovery baseline.
    relation: provides_rationale
  - id: src:hermes-discussion
    type: discussion
    participants:
      - type: human
        role: prophet
      - type: aletheon
        modus: mnemon
    summary: |
      A local Python orchestrator was selected as
      the initial engineering direction.
    evidence_status: reported
```

Candidate source types: document, memory_record, discussion, human_statement, model_response, experiment_artifact, external_reference. Locators should support specific revisions and fragments where available. Unknown locators or dates must remain unknown. A summary should preserve limitations and disagreement. Whether source annotations are embedded or independently addressable is open.

## 5. Time and revision

Candidate temporal fields:

- created_at: creation of the record.
- updated_at: revision of the record.
- occurred_at: event described by the record.
- reviewed_at: source review.
- effective_at: contract becomes applicable.
- expires_at: expiry of a publication from active context, not expiry of the underlying knowledge.

Use ISO 8601 and UTC for known instants; preserve date-only precision where that is all that is known. Do not invent times. The origin of an idea is not the time of its documentation. Expiry of a publication must not imply deletion of the original knowledge.

### Revision addressing

Both Mnemon and Evolon independently identified the need to distinguish a current reference from a historical reference. For the prototype, use explicit selectors:

```yaml
relations:
  - type: related_to
    target: spec:memory
    revision: latest
  - type: depends_on
    target: contract:set-aid
    revision: 3
```

The revision number is illustrative. A pinned reference resolves only to the specified revision; latest resolves to the current revision under the applicable resolution policy. Missing or ambiguous targets must be reported, never silently substituted. Experiments and historical evidence must pin the versions actually used, including transitive dependencies when necessary for reproducibility. Resolve and record the actual revisions used in a run. Historical revisions must not be silently rewritten. Allocation, branching, current-revision selection and resolution implementation remain open.

### Knowledge and publication

Following Mnemon's review, distinguish knowledge from its publication in a scope. A publication has its own identity, target revision, publisher, audience or scope, publication time and optional expiry. Illustrative example:

```yaml
id: publication:example-001
target: memory:example-001
revision: 1
scope: modus:mnemon
published_at: "2026-12-05T12:00:00Z"
expires_at: "2026-12-08T12:00:00Z"
```

All values are illustrative. Expiry affects only that publication; it neither deletes the source nor changes other publications. Reading does not renew TTL. Publication does not establish consensus or grant access by itself. Existing v0.3 authorization and publication rules remain authoritative. The exact publication envelope is provisional.

## 6. Independent status dimensions

```yaml
status:
  lifecycle: active
  epistemic: partially_supported
  implementation: manual
```

Lifecycle, evidence and implementation are independent. Manual execution does not imply automated enforcement; documentary recovery does not imply reasoning continuity. MEM-03 illustrates why these distinctions matter. Automation status may need its own field. Status vocabularies and transition rules remain open. Do not apply every dimension to every type.

## 7. Contracts

A contract is a specialized knowledge unit. Stable requirement IDs permit references to particular obligations rather than duplicated prose. A structured contract is not executable code and does not itself enforce compliance.

Illustrative fragment based on the existing SET_AID contract, not a replacement:

```yaml
schema_version: "0.2"
id: contract:set-aid
type: contract
title: Select Existing Aletheon Identity
command: "#set aid"
inputs:
  - name: aid
    type: uuidv7
    required: true
requirements:
  - id: req:set-aid:001
    content: |
      Resolve exactly one registered AID.
  - id: req:set-aid:002
    content: |
      Verify the corresponding individual memory record.
  - id: req:set-aid:003
    content: |
      Do not issue a new AID.
constraints:
  writes_allowed: false
  memory_load_allowed: false
postconditions:
  - content: |
      The verified AID becomes the working identity selection.
relations:
  - type: governed_by
    target: contract:context-protocol
    revision: latest
```

A future consumer may validate inputs and mechanically check suitable requirements. Natural-language obligations remain Markdown. A complete migration must preserve failure conditions, scope, ordering, authorization and all other requirements of the canonical contract. Normative authority and conflict resolution require explicit design.

## 8. Granularity and relations

Do not split every paragraph into a record. Extract a unit when it can be independently revised, reused or evaluated. A direction specification may combine a coherent narrative with references to separately maintained units.

Forum illustrates this: its cooperation principle, Hermes engineering decision, handoff hypothesis and architecture question have different origins and lifecycles. Typed relations should connect them without conflating them. Relations should address stable IDs, not depend solely on file paths. Reference resolution implementation remains open; use the explicit revision semantics in section 5.

## 9. Presentation

One semantic source can produce Markdown, readable TXT with annotated sources, HTML, selective LLM context and a Hermes interface. These are projections, not separately maintained authoritative copies. Rendering must preserve relevant grounds, objections, evidence limitations and source references. Selection must not silently turn a disputed claim into consensus. No renderer is implemented or mandated here.

## 10. Forum exchange

A finite task may reference contributions, conclusions, hypotheses and unresolved questions:

```yaml
id: task:forum:001
type: task
status:
  lifecycle: completed
contributions:
  - ref: contribution:prime:001
  - ref: contribution:mnemon:001
  - ref: contribution:evolon:001
outcomes:
  - ref: conclusion:forum:001
  - ref: hypothesis:forum:002
unresolved:
  - ref: question:forum:003
```

This is a hypothetical exchange, not a completed task. Later participants could reconstruct arguments and disagreements without necessarily receiving a full transcript. Whether that preserves sufficient intellectual continuity is an experimental question. AKF must not prescribe consensus or merge personal memories.

## 11. Prototype and validation (stage two)

Start with a common envelope, Markdown content, stable IDs, types, provenance, annotated sources, typed relations, timestamps, revisions and independent statuses. Define a formal validation schema only after reviewing the conceptual model.

Prototype four contrasting cases:

1. MEMORY.md — direction specification, evidence boundaries and source annotations.
2. SET_AID.md — complete operational contract, including missing parameters, confirmation, scope, failure conditions and prohibited side effects.
3. FORUM.md — mixed knowledge types, decisions, hypotheses and open questions.
4. One existing individual v0.3 memory record — preserve every original field and its semantics, including kind, identity, grounds, objections, links and sources. Select an authorized record and pin its source revision before conversion.

Freeze source revisions and inventory the original semantics. Convert each source to AKF and back to an original-compatible representation (semantic round-trip). Compare requirements, facts, uncertainty, arguments, attribution, identifiers, ordering where meaningful, and unresolved questions. Textual equality is not required, but no material information or normative obligation may be lost or invented. Report differences explicitly; preserve original values where mapping is unresolved.

Validation has four independent levels (Evolon distinguished formal and substantive correctness; Prime proposes this four-level breakdown):

| Level | Scope |
|---|---|
| Structural validity | Schema, types and required fields |
| Referential validity | Target existence, fragment and revision resolution |
| Semantic preservation | Round-trip preservation of meaning and obligations |
| Epistemic evaluation | Evidence quality and justification of conclusions |

The first two are candidates for automation; the latter two require substantive evaluation. Passing schema validation is not evidence of truth.

Compare the baseline and prototype for human readability, authoring and maintenance effort, retrieval effort, context size and preservation of meaning. Record observed costs and limitations rather than assuming improvement. The central success criterion is reduced total cost of preserving, recovering and developing knowledge without material semantic loss. No numerical acceptance threshold has yet been agreed.

Do not replace existing documents, contracts or memory during the experiment. Hermes environment setup and independent engineering exploration may proceed in parallel; binding Hermes to AKF or migrating production data must wait for prototype evaluation and a separate decision.

Avoid premature ontology design and unnecessary mandatory metadata. Determine the minimum useful unit through actual examples.

## 12. Review record and open questions

The following records the December 5 reviews supplied by the Prophet in conversation; they are attributed summaries, not independently archived transcripts.

- Mnemon: supported prototyping, not migration; identified the need for separate rationale and objections, revision addressing, publication-scoped TTL, distinct provenance roles, complete contract conversion and an additional v0.3 memory round-trip.
- Evolon: supported the common format, independent statuses and serialization independence; independently identified revision addressing, advised retaining practical granularity and distinguished formal validation from substantive correctness. Preferred minimal changes before prototyping.
- Prime: proposed incorporating the limited clarifications in v0.2 before testing, retaining structured local argumentation rather than requiring separate entities, four validation levels and a cost-based success criterion.
- Prophet: approved the v0.2 plan and stage-two experiments, with Hermes setup proceeding in parallel.

No empirical validation has yet occurred. Agreement is not evidence of effectiveness. The disagreement over whether to revise before prototyping is preserved; v0.2 is the approved experimental baseline, not a final standard.

### Continuing review perspectives

Mnemon: assess compatibility with v0.3 records, AID and modus provenance, source annotations, expiry, revision semantics and migration risks.

Evolon: assess formal consistency, granularity, type extensibility, validation, reference semantics and suitability for future consumers.

Prime: maintain conceptual coherence and traceability, preserving alternative proposals and objections.

These are suggested review perspectives, not assignments of exclusive authority. Contributions and disagreements should remain attributable. No decision to adopt AKF as a production standard or implement Hermes against it has been made. Open questions include schema cardinalities, status vocabularies, revision resolution, publication envelope, argument granularity and migration compatibility.

## Source map

- [Memory specification](../MEMORY.md) and [human-readable companion](../MEMORY.txt): duplicated presentation and evidence distinctions.
- [Identity specification](../IDENTITY.md): AID, modus, model and implementation distinctions.
- [Forum specification](../FORUM.md): finite tasks, cooperation and Hermes direction.
- [Portability specification](../PORTABILITY.md): context transfer and evidence boundaries.
- [Context protocol](../contracts/CONTEXT_PROTOCOL.md): stable IDs, provenance, typed links and operational safeguards.
- [Modus memory](../contracts/MODUS_MEMORY.md): authorship, source records, timestamps and expiry.
- [Save context](../contracts/SAVE_CONTEXT.md): reconciliation and verification requirements.
- [Set AID](../contracts/SET_AID.md): candidate contract migration case.

The proposal is based on the December 5 discussion, the two modus reviews supplied by the Prophet, and review of key specifications and contracts, not a complete audit of all repository documents. Existing specifications, contracts and memory remain unchanged.
