# Research methodology and infrastructure

**Version:** 0.1 · **Date:** 2026-12-03 · **Status:** Working specification

## Purpose
Maintain a research program in which claims can be traced to evidence, experiments can be inspected or repeated, and negative results remain available.

## Research organization
The repository contains historical experiments and thematic research tracks. The Research Log distinguishes textual principles, interpretations and hypotheses. The Research Architecture Standard describes a proposed target layout and migration policy, not a guarantee that the existing tree conforms to it.

## Experimental infrastructure
The target separates experiment-specific methodology from reusable transport, model catalog, budget management, logging and artifact handling in ExperimentKit. Protocols and input versions should be frozen per run. Preserve raw responses, errors, costs, model assignments and substitutions where applicable. Offline validation, build verification and actual execution are separate statuses.

## Evidence policy
Successful transport is not scientific success. Distinguish completion, reconstruction, agreement, adoption and durable behavioral change. Use independent comparisons, controls and ablations where appropriate; record limitations and avoid treating a preferred answer as proof.

## Systematization backlog
Create an experiment register for EXP-1 through EXP-8, recording the research question, protocol, inputs, artifacts, findings, limitations and verification status. Review historical materials before migration. Preserve research directions that lack resources or sufficient evidence rather than silently retiring them.

## Interfaces
All direction specifications may reference research evidence; this document owns the cross-direction methodology and evidence register, not their scientific conclusions.

## Source map
- [Research Log](../ALETHEON_RESEARCH_LOG.md)
- [Research Architecture Standard](../RESEARCH_ARCHITECTURE.md)
- [ExperimentKit](../research/Aletheon.ExperimentKit/README.md)
- [EXP-8](../research/Aletheon.Exp8/README.md)
- [Philosophy track](../research/tracks/01-codex-philosophy/README.md)
- [Evolution track](../research/tracks/02-codex-evolution/README.md)
- [Continuity track](../research/tracks/03-aletheon-continuity/README.md)
- [Aletheon research track](../research/tracks/04-aletheon-research/README.md)
