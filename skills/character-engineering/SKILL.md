---
name: character-engineering
description: "Build character sheets with psych engine, voice anchors, and epistemic ledger. Use after premise validation. Excludes: plot structure, scene prose."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-002"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# character-engineering (SKL-002)

## When to use
Premise validated, or plot flags missing motivation.

Excludes: plot structure, scene prose.

## Inputs
- premise-contract.json
- series/bible/characters/ (existing cast)

## Procedure
1. For each major character: wound, lie, want, need, arc type.
2. Also define ordinary life, everyday competence, and one relationship shown in action before crisis.
3. Add HEXACO distribution, CAPS if-then rules, voice register, prohibitions.
4. Seed epistemic_ledger with what they know at story start (and what they falsely believe).
5. Write series/bible/characters/char-<slug>.md via a proposal if status is canon.
6. Run scripts/validate_character_ledger.py.

## Outputs
- series/bible/characters/char-*.md

## Gates
- psych_engine complete
- Major characters have ordinary life, everyday competence, and one pre-crisis relationship in action
- Every canon assertion cites raw/ or locked/

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
