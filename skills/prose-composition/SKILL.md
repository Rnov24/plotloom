---
name: prose-composition
description: "One polish pass on a fresh scene draft for rhythm and clarity without changing outcomes. Use right after scene-writing, round 0 only. Excludes: structural moves, fact extraction."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-008"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# prose-composition (SKL-008)

## When to use
Completed SKL-005 draft, revision_round == 0.

Excludes: structural moves, fact extraction.

## Inputs
- draft scene
- craft/style-sheet.md
- voice profile

## Procedure
1. Tighten rhythm, cut filler, keep dialect and free indirect discourse intact.
2. Do not add characters or change plot outcomes.
3. One pass only; further changes go through editorial skills.

## Outputs
- polished draft scene

## Gates
- Exactly one pass
- Voice preserved

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
