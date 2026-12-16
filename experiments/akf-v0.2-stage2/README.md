# AKF v0.2 — stage-two practical evaluation (revised)

**Date:** 2026-12-16  
**Author:** Prime modus (prototype conversion, test design and evaluation)  
**Status:** Experimental results. Not an adopted format, migration, executable contract or Hermes integration.

This report replaces the earlier evaluation in this experimental branch. It retains the original round-trip regression cases but changes the primary question: **Does AKF make knowledge easier to address, relate, recover, revise and present without losing its meaning?** The size of a serialized fixture is not a success criterion; the format intentionally adds information about knowledge.

## 1. Frozen baseline and evaluation design

Repository commit: [3046be862992a3c954325b418bdcb768b3f59dfa](https://github.com/NecroWit/CODEX-DUBITATIONIS/commit/3046be862992a3c954325b418bdcb768b3f59dfa).

Specification: [AKF v0.2](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/formats/ALETHEON_KNOWLEDGE_FORMAT.md), blob `f34f09bebc20cfa948f8bf6c24d2dc3332653bc2`.

Four samples:
- [MEMORY.md](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/MEMORY.md) and its TXT companion.
- [SET_AID.md](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/contracts/SET_AID.md).
- [FORUM.md](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/FORUM.md) and its TXT companion.
- One existing record of Prime's own individual v0.3 memory: `mem:prime:identity-continuity-mechanisms-2026-11-17`, in `context/v0.3/agents/prime.yaml`. This was source inspection for the experiment, not an AID selection or memory load. No other individual memory files were read.

The trial has three parts:
1. Preserve every original obligation, argument, evidence caveat, source annotation and meaningful ordering. Reconstruct originals from serialized units.
2. Compare task-oriented retrieval from the original MD/TXT/YAML and from AKF. Both adapters may use known sections and fields. Do not force the baseline to load entire files when not necessary.
3. Exercise maintenance and identity invariants with in-memory, explicitly synthetic changes: move a unit, introduce a revision, change one passage, corrupt a location, reorder objections and expire a publication.

The common corpus contains seven units. The standard does not yet prescribe a concrete resolver, current-revision policy or serialization. Accordingly, `document`, `legacy_v03`, `status_scope`, legacy pointer/unknown-selector metadata and the in-memory catalog are experimental implementation choices. Prototype knowledge IDs (except the original memory record ID) and revision numbers are local trial allocations, not canonical registrations.

## 2. Result at a glance

| Criterion | Result | Interpretation |
|---|---|---|
| Preservation of original knowledge | Pass, four cases | Format can represent all selected contents and explicit qualifications |
| Task-oriented recovery | Pass, 43/43 content checkpoints for both representations | Equivalent meaning; AKF adds explicit addresses, status, relations and source metadata |
| Relationship stability under relocation | Pass, controlled simulation | Four incoming AKF relations retained without edits; old location deliberately reused by a decoy |
| Single authoritative content change | Pass, controlled simulation | Two generated views reflect one content edit; historical revision is unchanged |
| Revision and local argument addressing | Pass, controlled simulation | Pinned and current views are distinct; reordered items retain their identifiers |
| Source and provenance resolution | Partial | Legacy pointers and unknown historical revisions remain unresolved as native AKF references |
| Publication semantics | Pass, synthetic scenario | Expiry affects publication visibility, not knowledge; authorization remains separate |
| Human readability and future model usage | Inspectable but not independently measured | Generated projections available; no model or human comparative usability study |
| Epistemic validity of the underlying claims | Not evaluated | Preservation of evidence labels does not verify the claims themselves |

**24 automated checks passed.** Test groups include the original ten preservation checks and fourteen operational checks. They test properties of the fixture, not a deployed implementation.

## 3. Preservation of existing semantics

| Sample | AKF representation | Round-trip |
|---|---|---|
| MEMORY | One specification unit, scoped implementation/evidence status, annotated sources | Original Markdown byte-for-byte; inherited source annotation text and reading note retained |
| SET_AID | One contract, six ordered requirement blocks with IDs; explicit inputs and constraints | Original contract byte-for-byte, including failure paths and switching confirmation |
| FORUM | Specification plus a candidate principle, question group and engineering decision | Original Markdown byte-for-byte, including order; proposal/decision boundaries intact |
| Prime memory | One compatibility unit, separately addressed rationale and four objections; original kind, status, identity, links and sources | Exact parsed original record equality and matching parent v0.3 identity metadata |

The conservative conversion uses original phrasing to make loss visible. This is not evidence that arbitrary paraphrasing or automatic semantic migration will be safe. A missing annotation is left unknown rather than fabricated.

Negative controls detect omitted identity switching confirmation, an omitted objection, reversed TTL semantics and promotion of an unadopted Forum principle. Additional case-specific checks detect disagreement between SET_AID's structured no-write/input flags and the original obligations. Such checks do not establish generic semantic validation.

## 4. Practical selective recovery

Six explicit usage scenarios were mapped to known addresses or sections in each representation. For fairness, the legacy adapter directly selects Markdown headings or YAML fields and the separate round-trip checks compare the TXT annotations. The 43 content checks use the MD and selected original YAML record, which already contain those passages; no full-document requirement or artificial search penalty is introduced. The AKF consumer selects addressable units and local blocks, follows typed links and returns bounded, source-linked packets.

The checklist is derived from the frozen material. Tests use exact phrases (whitespace normalized) to verify presence of critical semantic constraints. These are manually authored queries and checks, not a blinded natural-language benchmark. A matching phrase is not proof of reasoning or epistemic truth. The metadata checks are separate from the content score.

| Practical query | Required checkpoints | Legacy | AKF |
|---|---:|---:|---:|
| What was agreed for Hermes, and what remains unimplemented? | 6 | 6 | 6 |
| What must be checked before `#set aid`, and what is forbidden? | 13 | 13 | 13 |
| What does the MEM-03 evidence establish, and what is missing? | 6 | 6 | 6 |
| How do publication expiry and memory consolidation differ? | 8 | 8 | 8 |
| Does Forum cooperation require agreement? Are its research plans adopted? | 5 | 5 | 5 |
| What are the grounds and objections to continuity claims? | 5 | 5 | 5 |
| **Total** | **43** | **43** | **43** |

The AKF result is more than a substring. Each packet carries a stable unit address and revision, a type, status, originating source and source annotations. Contract packets retain every normative requirement; research packets retain rationale, objections and limitations. For the cross-document Hermes question, the adapter follows:

```text
decision:forum:hermes@1
    part_of -> spec:forum@1
        related_to -> spec:memory@latest (resolved to revision 1 in this trial)
```

This returns the original candidate model and tooling, the distinction between initial engineering direction and an adopted Forum architecture, and the limits of the manual memory MVP. Removing the memory-boundary part causes the relevant checkpoint to fail. A contract packet cannot treat its governing legacy pointer as a resolved AKF unit: its separately preserved source remains a legacy document.

The generated [human-readable projections](PROJECTIONS.md) are derived from the same fixture, not separately authored answers. Tests verify that the projection can be emitted without reopening the original document and includes the content constraints, address, origin and sources. Human readers can review the actual result and compare it with the source. We have not yet established lower reading time, lower reasoning cost or automatic natural-language route quality. The route mapping was supplied by the experiment author; the same author evaluated both forms.

## 5. Knowledge linkage and maintenance

### 5.1 Relocate a knowledge unit without changing what it means

Simulate moving `specifications/FORUM.md` to `specifications/collaboration/FORUM.md`. In the five baseline documents, enumerate relative Markdown links and unpinned repository URLs. Compare their original and post-move target paths.

**Result:** ten link occurrences in four documents require correction: three incoming/maintained-document references and seven relative links originating in the moved file. This is limited to the trial documents, not a repository-wide count. Pinned historical sources are not moved or rewritten.

In the AKF corpus, move the corresponding unit in a trial placement catalog. Keep content at its new location and deliberately put an unrelated unit at its old location.

- Four incoming AKF relations still resolve to `spec:forum@1`.
- Zero typed relation edits.
- One placement-catalog edit.
- All seven units and historical source metadata remain unchanged.
- A corrupted placement pointing at a different unit or a missing location fails with an explicit error; it never returns the unrelated unit as the requested letter.

This is an operational demonstration of indirect addressing. The improvement depends on a correct resolver/placement map, not on YAML itself. Historical links remain pinned to the original Git content; the old MD-compatible projection intentionally preserves its original paths.

### 5.2 Change one authoritative statement and regenerate views

Append an explicitly synthetic marker to the existing Memory sentence “Preserve a Markdown interface.” It occurs in both legacy MD and TXT.

- Baseline: edit only MD; the TXT remains stale. Both independently maintained passages must be updated for a synchronized presentation.
- AKF: append a new experimental revision containing one content edit; regenerate the Markdown and annotated human-readable views. Both show the change and the pinned old revision still reconstructs the original.
- Result: one logical knowledge edit, two synchronized views, prior historical representation unchanged.

This tests the distinction between maintained knowledge and derived presentation. It does not claim an AKF deployment has a renderer or that no baseline generator could achieve the same property.

### 5.3 Refer to current and historical knowledge separately

Create an experimental second revision of the actual Hermes decision (synthetic marker only) and designate it as current in the trial catalog. A pinned reference still returns revision 1; latest returns revision 2. The original Forum aggregate continues to render its explicitly pinned constituent, while a new parent revision can explicitly select the new child.

Attempt to overwrite an existing revision, address a non-existent revision or resolve latest without an unambiguous designation: fail closed.

The practical result is safe historical reconstruction, not automatic propagation of every change to every aggregate. The current-revision policy and whether views track current or pinned children must be defined, not guessed. These revision changes are simulated, not actual project decisions.

### 5.4 Address individual reasoning and preserve origin

The Prime record already contains typed rationale/objections in v0.3, so this capability is not wholly new. AKF demonstrates explicit local block addresses, e.g. `mem:prime:identity-continuity-mechanisms-2026-11-17@1 / objection-002`. Reordering the objections in a synthetic revision retains the explicitly selected objection's identity; searching for a nonexistent block fails, rather than substituting another argument.

The packet includes original uncertainty, the owner (not an inferred author), proposal status, grounds and all four objections. Source paths remain independently traceable; the historical evidence labels are preserved without being upgraded.

### 5.5 Distinguish publication lifetime from knowledge lifetime

Using the selected real memory unit, create two **synthetic** publications targeting the same revision with distinct scopes and expiry times. Test retrieval just before and exactly at one expiry boundary.

- With both scopes authorized, two publications are visible before expiry and one after the boundary.
- Authorization for only one scope returns exactly that scope's publication; without authorization, none is returned.
- Reading leaves expiry and publication objects unchanged.
- The underlying knowledge unit and other publication remain intact.

This demonstrates that TTL is a property of exposure, not truth, identity or persistence. It does not implement a scheduler, garbage collector, real publication policy, or storage service.

## 6. Limitations actually found

1. **Native/legacy relationship gap.** The 18 typed relation instances in the corpus comprise eight native resolved relations, eight existing but unmigrated document pointers, and two legacy memory links without historical revision selectors. A pointer is not a resolved AKF unit. Do not invent `latest` semantics when the old selector is unknown.
2. **Stale historical source.** Prime's selected memory still references `context/CONTEXT_PROTOCOL.md`, absent in the frozen tree. The current candidate path is `specifications/contracts/CONTEXT_PROTOCOL.md`. Preserve the old locator and report it as unresolved rather than silently repairing history. Two external sources in the memory were not independently fetched. Legacy source annotations without a summary are reported as missing, not filled by inference.
3. **Context closure is necessary.** A standalone unit can be relevant but insufficient. In particular, Hermes's decision must not lose its parent Forum design boundary or the memory implementation limitation. The retrieval route in this trial is explicit. General dependency selection and source/claim granularity require further work.
4. **Structured metadata can contradict Markdown.** The case-specific no-write / missing-input checks catch concrete conflicts. AKF needs a clear rule for authoritative obligations and structured projections. Correct structure cannot establish correct meaning.
5. **Granularity remains experimental.** The three extracted Forum units have different lifecycles and are independently addressable, making them useful in the test. But arbitrary MEMORY headings are still selected by label, not stable local IDs; renaming them would require route maintenance. Prefer local IDs for independently needed fragments, not mandatory explosion into units.
6. **Source/provenance and status require precision.** Presence of a source path is not evidence of the claims attributed to it. Partial support of documentary recovery is not evidence that memory systems or reasoning transfer are universally validated. Record-level provenance does not establish the original authorship of every idea.

Four validation levels remain distinct: basic structural checks pass on this fixture; referential validation is partial; semantic preservation passes for the conservative transformations and defined checks; independent epistemic evaluation has not occurred. No formal schema, user trial, live cross-model recovery, natural-language retrieval benchmark, token cost measurement or deployed Hermes was tested. The same reviewer designed and ran the tests.

## 7. Conclusion and next step

**The practical advantage demonstrated is not compression. It is the ability to preserve an explicit identity, relationships, provenance and historical meaning while regenerating different representations from a shared knowledge source.**

On these samples, AKF preserves the original knowledge; it enables relationship traversal and identifiable arguments; it prevents address changes from requiring semantic relation edits in the prototype; and it separates revision, report, publication and evidence status. Most of these properties were already partially present in the memory model; AKF provides a way to express them consistently across specifications, contracts, research and memory.

Continue AKF in R&D. This trial supports the concept and its engineering direction. It does not yet authorize production migration or require Hermes to consume AKF. The next useful trial is independent review by Mnemon and Evolon: use the six questions against equivalent material and audit which fragments and dependency context are needed, identify missing information, compare actual reading/authoring effort, and validate the rules for a minimal envelope. Then repeat on a separate small model once available. Avoid adding format complexity solely because it is technically possible.

## 8. Reproduce

From a repository clone with the frozen commit available, install PyYAML and execute:

```sh
python -m pip install PyYAML
cd experiments/akf-v0.2-stage2
python prototype.py
python test_prototype.py
python usage_trial.py
```

- [fixtures.yaml](fixtures.yaml): seven trial units, not active knowledge.
- [prototype.py](prototype.py): conservative conversion and original/human projection.
- [usage_trial.py](usage_trial.py): explicit catalog, task packets, legacy comparison and synthetic maintenance cases.
- [test_prototype.py](test_prototype.py): 24 automated checks.
- [PROJECTIONS.md](PROJECTIONS.md): human-readable results of the six routes, generated from the fixture.

The optional local connector input used on the initial run is not committed. When absent, the scripts reconstruct the frozen original inputs via read-only `git show` and `git ls-tree`. The tests ran with PyYAML 6.0.3. The branch contains only experimental artifacts; no active contract or memory was modified.
