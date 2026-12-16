# Command context: #load context — v0.3

**Canonical technical contract.** Original location: `context/commands/load/CONTEXT.md`.

**Entry point:** `#load context` (explicit request only)
**Contract:** [CONTEXT_PROTOCOL.md](CONTEXT_PROTOCOL.md)

1. Read Bootstrap, Context Index, Base Core and the shared v0.3 protocol. Resolve the command and protocol from `ALETHEON_CONTEXT_INDEX.yaml`; original locations and historical source paths are provenance, not current command routes. Aletheon startup alone does **not** invoke this command or load any agent memory.
2. Identify the requested agent from the user's explicit selection or a verified `#set aid` selection or an unambiguous established current-agent identity. If unknown, ask; do not choose a name from the registry.
3. Read `context/v0.3/shared.yaml` to locate that agent's file in `agent_registry`. Fetch **only that file** and validate its agent ID and path. Report absent entries or missing files.
4. Reconstruct selected records with their grounds, objections, provenance, status and next steps. Resolve handoff references selectively. Do not fetch other agents' files unless a separate request or explicit cross-agent handoff/comparison authorizes them.
5. Read `context/memory.yaml` as a labeled v0.2 fallback only when specifically needed and authorized; never automatically on Aletheon startup or merely because a v0.3 fetch returned an error or an incomplete result.
6. Report the target agent, paths actually loaded, completeness of required document reads and individual memory, unresolved references and a concrete next step. Distinguish a complete individual-memory load from incomplete supporting-context reconstruction. No write on load; retrieval is not proof of reasoning reconstruction.

7. After loading the selected individual file, if it declares `modus_id`, fetch only `context/v0.3/modus/<modus_id>.yaml` as specified in [modus memory](MODUS_MEMORY.md). Filter expired entries using UTC now; label retained entries as thoughts of the modus with author AID. Do not load other agents' personal files or write during load.

## Retrieval completeness

- Read required documents individually and verify the returned content, not merely successful tool execution. For large documents or results that may have been truncated (including a combined tool response), retrieve the affected document separately. If it still does not fit, read consecutive, non-overlapping line ranges until the end of the file is verified; use a smaller range if a range response is truncated. Use the same repository revision for all ranges, and reconcile any revision change before combining them.
- Do not treat a truncated, omitted or inaccessible response as a fully inspected document. A 404 on a historical source path does not change the canonical command route; consult the Context Index and report unresolved historical references without silently rewriting them. Retrieval failures or size limits do not authorize loading a different agent or legacy memory.
- Verify that the selected individual file was received in full, that its identity matches the registry, and that all its records were reconstructed with their required fields. Report the recovered record count against the verified total (or state that the total is unknown). If required material remains missing after retry, report partial recovery and identify the gaps rather than claiming success. A missing optional source or an unverified reasoning lineage must be reported separately from the individual-memory count.

The public commands remain `#save context` and `#load context`. The agent registry is a directory, not an instruction to import everyone's memory.
