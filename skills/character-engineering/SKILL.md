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
2. Ground the wound in a formative cost or lesson suited to the book. Identify a strategy that serves the character in ordinary life and a relationship where the same strategy costs them something.
3. Give important supporting characters an aim of their own and a reason to help, resist, or walk away. Show a recurring relationship through an exchange of work, attention, status, favors, or care before the crisis.
4. Develop one private pleasure, ambition, embarrassment, or principle that changes a decision on the page. For recurring relationships, track the last exchange that changed trust and the behavior it makes possible next. Place future changes in planning and use evidence from accepted scenes for established history.
5. Add HEXACO distribution, CAPS if-then rules, voice register, and prohibitions. Turn labels into observable choices. Try the same request from a trusted person and a stranger, and distinguish how the character responds and speaks to each.
6. Seed the epistemic ledger with what they know, suspect, or falsely believe at story start. Put future turning points in the beat sheet, which is kept out of the writer's POV context.
7. Write series/bible/characters/char-<slug>.md via a proposal if status is canon.
8. Run scripts/validate_character_ledger.py.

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
