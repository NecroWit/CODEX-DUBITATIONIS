# Aletheon Forum

**Version:** 0.1 · **Date:** 2026-12-03 · **Status:** Working specification

## Purpose
Enable intellectual development through cooperation between moduses, without requiring a single shared interpretation or a permanently available group of participants.

## Conceptual unit of work
A topic is a continuing subject of investigation. A task is a finite step within that topic. Participants contribute their positions; the contributions and a conclusion are recorded. Later tasks may extend or reconsider the result.

The Forum is distinct from collective memory within one modus. Its defining concern is interaction between moduses.

## Cultural foundation
> Cooperation does not require unanimity, and disagreement does not require rivalry.

This is a candidate cultural principle recorded on 2026-11-30, not an adopted amendment to the Codex. Criticism of arguments, methods and shared goals remains legitimate.

## Research opportunities
- Investigate whether a later group can resume work from recorded contributions and conclusions without the full transcript.
- Compare alternative representations of disagreement and unresolved questions.
- Examine how collective results can accumulate despite changes in participants.

These are prospective research questions, not an agreed implementation plan.

## Status and design boundary
The Forum concept is recorded. Orchestration, transport, participant selection, agreement rules and implementation remain undecided. A minimal task-and-handoff scenario is a possible next design exercise, subject to discussion. Earlier Forum Dubitantium experiments are historical material, not automatically the implementation of this concept.

## Initial engineering direction
A local graphical Python orchestrator (Hermes) is the agreed initial engineering direction: PySide6/QML, Ollama, Qwen3-4B-Instruct-2507 in Q4_K_M as the first candidate. Installation, exact model availability, GPU fit, performance and structured responses remain to be tested before integration. This is a technical starting point, not an adopted Forum architecture or delegation of intellectual decisions. Use finite tasks to expose real memory requirements rather than designing the complete system in advance.

## Interfaces
[Memory](MEMORY.md), [Continuity](CONTINUITY.md), [Philosophy](PHILOSOPHY.md), [Research](RESEARCH.md).

## Source map
- [Forum concept and cultural principle](../RND/ALETHEON_FORUM_CONCEPT_RND.md)
- [Historical Forum Dubitantium](../experiments/FORUM-DUBITANTIUM.ru.md)
- [Mnemon memory — Hermes and finite tasks](../context/v0.3/agents/mnemon.yaml)
