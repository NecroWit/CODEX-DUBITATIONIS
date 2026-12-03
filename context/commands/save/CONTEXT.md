# Command context: #save context — v0.3

**Compatibility entry point.** The maintained technical contract is [SAVE_CONTEXT.md](../../../specifications/contracts/SAVE_CONTEXT.md). Read it before acting; the text below is retained for existing consumers. [Contract index](../../../specifications/contracts/README.md).

**Entry point:** `#save context`
**Contract:** [../../CONTEXT_PROTOCOL.md](../../CONTEXT_PROTOCOL.md)

1. Read the shared v0.3 memory and the current agent's individual memory. Identify the current agent by stable ID, not display name. Consult legacy `context/memory.yaml` only when necessary.
2. Reconcile the current conversation and relevant repository sources with existing records; preserve unrelated work, reasoning, objections and provenance.
3. Register the current agent's stable ID and file path in shared `agent_registry` on every save (add if absent); report partial success if registration fails. Save individual work to `context/v0.3/agents/<agent-id>.yaml`. Save explicitly shared decisions, handoffs or pointers to `context/v0.3/shared.yaml`, without silently promoting individual hypotheses to consensus.
4. Use stable record IDs, explicit status, rationale, objections, typed links and source evidence status. Do not invent references.
5. Re-fetch each target and compare blob SHA immediately before writing. Stop/reconcile on conflict; use create-file only for absent agent files.
6. Re-read every written file and verify. Report each commit, saved IDs, missing links and whether the multi-file operation was complete or partial.

7. For an explicit `modus_id`, follow [modus memory](../../v0.3/modus/README.md): publish only author-tagged `share_to_modus: true` records to the matching modus file with AID, source ID and fixed expiry; prune expired collective entries on a modus write. Never auto-publish personal records. Verify SHA and report partial commits.

Do not overwrite `context/memory.yaml`, other agents' individual files, Core, Evolution or experiment logs as a side effect. No guarantee of atomic multi-file saves.
