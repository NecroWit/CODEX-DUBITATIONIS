# AKF v0.2 — stage-two prototype trial

**Date:** 2026-12-16  
**Author:** Prime modus (prototype conversion and review)  
**Status:** Experimental results. Not an adopted format, contract, migration or Hermes integration.

## Frozen baseline

Repository commit: [3046be862992a3c954325b418bdcb768b3f59dfa](https://github.com/NecroWit/CODEX-DUBITATIONIS/commit/3046be862992a3c954325b418bdcb768b3f59dfa).

Format: [AKF v0.2](https://github.com/NecroWit/CODEX-DUBITATIONIS/blob/3046be862992a3c954325b418bdcb768b3f59dfa/specifications/formats/ALETHEON_KNOWLEDGE_FORMAT.md); blob f34f09bebc20cfa948f8bf6c24d2dc3332653bc2.

Sample sources:
- `specifications/MEMORY.md` (fc42c9cbc571e876bd421a869bd74ee7f4ceeb1b) and `MEMORY.txt` (e0521b8a82af77f09a072832be68da30a4df5c4f).
- `specifications/contracts/SET_AID.md` (9d0bde51b5e1bde11bbcfd7189cbdd5d91b7dd97).
- `specifications/FORUM.md` (0b2916ea4b99da8ff985ca33302a7fdcaa30c4be) and `FORUM.txt` (63c5e47fcd19f65483b36cdc1726d36f5a3ed7ac).
- Prime's own individual memory, `context/v0.3/agents/prime.yaml` (d3d3cb34b66f774fd21f686ab7fa0248655c58d6), one selected record: `mem:prime:identity-continuity-mechanisms-2026-11-17`. This is an inspection for the trial, not an AID selection or memory load. No other individual memory files were read.

## Method

Freeze the revision and inventory the original sections, requirements, statements of uncertainty, grounds, objections, links, source annotations, and identity metadata. Serialize seven units into YAML with Markdown content, then reconstruct the legacy representations from the serialized data. Compare against the actual sources. Preserve source annotations from the TXT companions, explicitly marking them as inherited, not newly verified. Keep original links for reconstruction and a pinned locator for snapshot observations.

This prototype uses temporary, nonstandard fields (`document`, `legacy_v03`, `status_scope`, `legacy_pointer_registry`, source annotation provenance and an explicit unknown legacy revision selector). IDs and revision 1 are local trial allocations, not registered canonical IDs. The registry points to unchanged files or record IDs: a legacy pointer is **not** a resolved AKF unit. The format does not yet define these extensions.

## Observed results

| Case | Conversion | Round-trip |
|---|---|---|
| MEMORY | One unit; independent implementation/evidence status with scope | Original Markdown exact; inherited source annotations and status note preserved; no claims reclassified as verified |
| SET_AID | One contract, six ordered addressable requirement blocks, input declaration, scope and constraints | Original Markdown exact; missing input, validation, uniqueness, limited fetch, verification, confirmation, no-write/no-load and context-loss safeguards preserved |
| FORUM | Parent specification, extracted candidate principle, question group and initial Hermes engineering decision | Original Markdown exact, including order; candidate principle remains unadopted; Hermes remains untested and not the adopted Forum architecture |
| Prime memory | One compatibility unit, four individually addressable objections, rationale, two legacy links, five sources and original v0.3 metadata | Exact parsed record equality, including original kind, status, source order, grounds, next action and legacy identity envelope |

Ten automated checks ran successfully. Four loss-injection controls detect removed switching confirmation, an omitted objection, reversed TTL semantics and falsely promoted Forum principle. These are regression checks against the frozen source, **not** proof of general semantic validation. No command was executed.

### Validation levels

- **Structural:** passed minimal hand-written checks on these fixtures, including round-trip serialization and unique unit and local requirement IDs. No formal AKF schema exists yet.
- **Referential:** partial. Of 18 typed relation instances, eight resolve to actual prototype units; eight point to existing unmigrated documents and two preserve unknown historical selectors. All local pinned document source paths used by the trial are found where a blob hash is supplied; this confirms presence, not authority or interpretation. The old source path `context/CONTEXT_PROTOCOL.md` within the selected memory is absent in the frozen tree; its likely successor is `specifications/contracts/CONTEXT_PROTOCOL.md`. The original path is retained with a missing snapshot observation. Two external URL sources in that record were not independently fetched; the model response dataset URL is unpinned. Synthetic resolution tests distinguish exact, missing, unknown and ambiguous references and reject fallback.
- **Semantic preservation:** passed for the selected originals under the conservative transformation. This is mostly a verbatim preservation trial, not a test of paraphrasing or reasoning reconstruction. The source-annotation summary and original note checks passed. An unreviewed source is left without an invented summary.
- **Epistemic evaluation:** not performed. The original evidence statuses have been preserved and scoped; their correctness has not been newly established. No independent reviewer participated in this run.

No publication with an actual TTL was converted; publication identity/expiry and history resolution across real revisions still require trials. The authoring effort, actual token cost, readability and independent selective retrieval accuracy have not been measured with users or models.

## Cost and retrieval observations

Measured UTF-8 bytes, not tokens. Baseline: the two MD/TXT pairs + contract + selected record serialized with the same YAML emitter; the baseline does not include its parent memory-file envelope. Prototype: the complete fixture bundle including legacy pointer registry and original metadata.

| Measurement | Bytes |
|---|---:|
| Baseline | 22,483 |
| Explicit prototype fixture | 35,956 |
| Forum original MD | 2,616 |
| Forum original TXT | 4,022 |
| Hermes decision only, full unit | 2,292 |
| Hermes decision projected: ID, revision, type, status, content, sources | 1,145 |
| Selected original memory record | 2,457 |
| Selected argument/source projection | 3,169 |

Full fixture overhead: **+59.9%**. The comparison is intentionally transparent: the fixture contains more metadata (pinned locators, IDs, registry, envelope, explicit review provenance) than the old documents. This is not a requirement of AKF. Selective retrieval reduces the engineering decision payload versus loading the whole Forum specification; however, that projection alone does not inherit every Forum-level caveat. A legacy memory record is already compact: even an argument-oriented AKF projection is larger in this example. No latency or token-saving claims are warranted.

## Findings and proposed next iteration

1. Preserve Markdown payloads. Addressable argument and requirement blocks work without a separate graph entity for every paragraph.
2. Make the minimal envelope smaller. Remove duplicated path/URL/blob provenance where derivable, deduplicate source annotations or refer to a shared source reference, and centralize snapshot metadata where safe. Keep source annotations distinct from source content. Measure compact and verbose projections separately.
3. Do not invent revisions. Define an explicit unknown/unresolved selector and a migration bridge for non-AKF targets; never silently upgrade a legacy link to latest or treat a legacy pointer as resolved AKF knowledge.
4. Make status scope explicit. Partial support of documentary recovery is not universal partial support of the whole memory architecture.
5. Define compatibility extensions with clear rules for unknown/external sources, original v0.3 kind and compound status, owner versus author identity, original link semantics and next action. Do not invent authorship, timestamps or old revision provenance.
6. Keep the practical granularity rule. The Forum extraction is useful, but child source annotations and repeated summary/context add overhead. Test whether a single coherent unit with selectable local blocks suffices before accepting mandatory child units.
7. Test human readability and genuine model retrieval on the existing MD/TXT and a compact AKF projection with the same queries. Ask Mnemon and Evolon to independently audit conversions, particularly SET_AID and v0.3 compatibility. Then evaluate a real publication TTL and pinned-revision scenario.

**Recommendation:** continue prototyping. Core representability looks promising; the current explicit serialization does not yet meet a demonstrated total-cost improvement criterion. Do not migrate specifications or bind Hermes to AKF until a compact projection and independent review have been evaluated.

## Reproduce

From a clone with the frozen commit available, install PyYAML and execute:

```sh
python -m pip install PyYAML
python experiments/akf-v0.2-stage2/test_prototype.py
```

`prototype.py` regenerates the experimental fixture from the frozen Git snapshot; the optional local connector input used for the initial run is not committed. By default it reconstructs inputs via read-only `git show` and `git ls-tree`. `fixtures.yaml` is the inspected trial corpus, not active knowledge. The tests compare exact source text and field-level memory equality. The test run used Python and PyYAML 6.0.3. No changes to production documents or memory are intended.
