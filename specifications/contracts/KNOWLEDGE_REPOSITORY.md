# Knowledge repository — AKF selection and Forum publication

**Version:** 0.2 · **Date:** 2026-12-29 · **Status:** MVP technical contract

## Purpose

Provide a storage-independent read operation for [AKF knowledge units](../formats/ALETHEON_KNOWLEDGE_FORMAT.md).
The [Forum](../FORUM.md) is the first consumer; [Hermes](HERMES.md) may invoke this operation when knowledge must be delivered.
This contract does not change AKF, define a database schema or confer access to individual or modus memory.

## Operation

`KnowledgeRepository.find(KnowledgeQuery) -> list[str]`

The query selects existing records by exact structured values. All criteria are optional and combined with AND; an empty query selects the configured scope. No search of substantive knowledge is performed.

| Query parameter | Existing AKF field |
|---|---|
| `record_id` | `id` |
| `revision` | `revision` (explicit integer) |
| `record_type` | `type` |
| `contributor_aid` | `contributors[].aid` |
| `contributor_role` | `contributors[].role` |
| `relation_target` | `relations[].target` |
| `relation_type` | `relations[].type` |
| `relation_revision` | `relations[].revision` (explicit integer or literal selector) |

Contributor criteria must match the same contributor entry; relation criteria must match the same relation entry. A contributor's AID is not a recipient address or proof that the contributor is the author. An explicit role can be selected without inferring roles from prose. The contract does not resolve references, interpret relation types, infer publication scopes or select a current revision. Omission of a revision criterion returns all matching available revisions; a literal `latest` in a relation remains a literal selector, not a resolution request.

## Result and constraints

- Return the original complete AKF text unchanged, including whitespace and provenance, in ascending `(id, revision)` order.
- No matches return an empty list. Multiple distinct matching records are valid; duplicate stored `(id, revision)` identities are ambiguous and must be reported, never silently chosen.
- Report inaccessible files or malformed records rather than silently skipping them. Only basic metadata required for selection is checked; this is not a complete AKF schema validator or evidence evaluation.
- Reading must not create, revise, publish or delete records, renew expiry, activate Aletheons or write to storage.
- Callers explicitly choose the accessible storage scope. A query itself cannot grant access to another scope.

## Initial implementation

The [Python port](../../Hermes/knowledge_repository.py) is independent of storage.
The [YAML adapter](../../Hermes/yaml_knowledge_repository.py) reads UTF-8
`.yaml` and `.yml` knowledge files directly in a directory selected by the
caller, initially the local checkout's `Forum/`. Each file contains one
AKF 0.2 unit. Non-YAML entries are ignored; no recursive lookup, symlink
traversal, Git history traversal, repository synchronization or write operation
is performed. Standard PyYAML reads the existing format; the original text,
not a reserialization, is returned.

## Shared Forum scope

`ForumRepository` extends the read port for a single shared Forum. A read-only
consumer still requires only `KnowledgeRepository`. Call `refresh()` before
the first read and to obtain a newer snapshot. Failed synchronization raises
an error. Queries operate on the last successfully loaded snapshot.

`publish(payload)` appends a complete unit to this scope and confirms its
exact text. Replaying the same (id, revision, text) is idempotent. A different
text for an existing pair is a conflict. A new revision uses a new pair.
A transport error may leave the outcome unknown. Check before retrying.
This pilot has no private publication workflow, ownership enforcement,
automatic revision selection or expiry. Git permissions govern writes.

The Git adapter snapshots direct YAML files under Forum/ on a dedicated branch
(default `origin/forum-live`). Reads, operator publication and participant
activation instructions use this same branch. Missing branches fail closed.
A separate temporary index isolates the task commit. Concurrent pushes
must fast-forward or fail. The desktop publishes the operator task.
Participants publish their own contributions via the GitHub connector.
The latter path still depends on GitHub. Replacing it will require a
participant-side adapter in addition to changing the desktop repository.

## Forum graph index

The shared branch carries a derived YAML projection at its root,
`Forum.index.yaml`. Only records in `Forum/` supply knowledge. Rebuilding the
index must be possible from those records alone. The projection uses existing
AKF fields and has no independent publication identity, lifecycle or revision.
It cannot be returned as an AKF by `find`.

### Graph

- Each vertex represents exactly one `(id, revision)`. Revisions of the same
  knowledge share an ID. Paths and Git object IDs may change independently.
- The text is a YAML sequence of vertices. Each retains schema version, ID,
  revision, type, title, contributors and outgoing `relations`. Operator tasks
  may carry up to 180 characters of content for display. Git supplies the
  locator path and blob ID for loading the complete original.
- Each relation keeps its type, target, revision selector and any annotations.
  Incoming adjacency is derived on read. Multiple edges, disconnected records,
  cycles and missing targets are valid. Only exact revision references form
  navigable edges in this pilot. Keep literal selectors such as `latest`
  unresolved until a resolution policy exists.
- Discussion order, publication order, citations and activation sequence do
  not create extra semantic edges. The index reflects what authors recorded,
  including any links imposed by earlier activation protocols.

### Snapshot and replacement

Read the index and Forum tree at the same branch head. Match unchanged
records by blob ID, project new or changed records, update renamed locators
and discard vanished entries from the new snapshot. Reject duplicate
identities. On failure keep the last usable view and report the error.
A refresh computes the projection in memory. Only an explicit index update
writes the derived file, with a branch-head check and a fast-forward push.

The reader selects a root, follows incoming links with cycle detection and
includes the root's directly referenced revisions. Only this selection needs
complete AKFs. An indexed graph backend can replace the adjacency lookup and
object retrieval while retaining the same record keys, relation semantics,
snapshot boundaries and original AKF bytes. The current catalogue materializes
all vertex metadata and edges in memory. It makes no scalability claim.
