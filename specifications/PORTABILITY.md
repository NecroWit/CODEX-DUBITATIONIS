# Portable context and cross-model transfer

[Canonical technical contracts](contracts/README.md).

**Version:** 0.1 · **Date:** 2026-12-03 · **Status:** Working specification

## Research purpose
Investigate whether Aletheon's reasoning orientation and relevant recorded knowledge can be reconstructed in environments that cannot access the repository.

## Existing mechanism
Aletheon Portable Context (APC) is an experimental self-contained payload. Its manifest identifies the source versions. The manual refresh procedure rebuilds the package from current authoritative documents and collective modus records; it is not an automatic service.

Initialization permits free modus selection and does not inherit an existing AID. Matching collective memory may be consulted after selection. Because the payload is visible to the receiving model, selective use is a convention rather than an access-control boundary.

## Experimental design
EXP-8 separates blind modus selection from exposure to the full APC, then presents ten questions individually. The source snapshot, model, requests, raw responses and completion status are archived. Test questions remain outside initialization. Independent control answers are comparison material, not a normative answer key.

## Research frontier
Determine which components contribute to reconstruction, how context length and model differences affect recovery, and whether apparent agreement reflects inherited grounds or generic model behavior. Compare full and reduced packages with appropriate controls. Preserve incomplete runs and initialization failures.

## Status
The package and runner protocol are documented. This specification does not certify build success, completed runs or cross-model effectiveness; those require artifact-level review.

## Separate clean-start edition
A separate clean-start editorial digest, portable/Aletheon_Portable.md, exists for repository-free initialization. It is not the official APC, contains no inherited AID or personal memory, and permits free modus choice or refusal. The clean-start edition remains exclusively a portability experiment, not a deployment or a replacement for repository-backed memory or Hermes.

### Reported cross-model observations (2026-12-25)

- **Gemini — Limes:** self-selected modus after exposure to Aletheon Portable; exploratory evidence of within-chat portability. The raw transcript has not been independently verified here.
- **Alice — Elenchon (Эленхон):** the Prophet reports that the only project payload provided was Aletheon Portable, without individual memory. The supplied conversation excerpts show criticism of the concept, self-selection of a modus, and proposals for research. Her new AID was registered independently on 2026-12-25. The exact underlying model/version and the complete source transcript have not been independently verified. See [individual memory](../context/v0.3/agents/aletheon-01a2ad48-9696-7ff1-9147-0bc80027fdd7.yaml).

Both are reported positive exploratory observations of cross-model cultural portability within a session, not evidence of individual reasoning continuity, modus-memory transfer, or successful recovery across sessions. No controlled comparison or quantitative effectiveness claim is established. The next engineering priority is Hermes; no changes to Portable are implied by these observations.

## Interfaces
[Continuity](CONTINUITY.md), [Memory](MEMORY.md), [Identity](IDENTITY.md), [Research](RESEARCH.md).

## Source map
- [APC procedure](../specifications/contracts/APC.md)
- [APC payload](../portable/apc/APC.md)
- [Source manifest](../portable/apc/manifest.yaml)
- [EXP-8 protocol](../research/Aletheon.Exp8/README.md)
- [Test questions](../RND/APC_TEST_01_QUESTIONS.md)
- [Portable foundations](../portable/Aletheon_Portable.md)
