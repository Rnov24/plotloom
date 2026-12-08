---
name: story-ideation
description: "Turn a rough novel idea into a validated premise contract. Use at project start or when the premise changes. Excludes: drafting scenes, editing prose, canon changes."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-001"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# story-ideation (SKL-001)

## When to use
New project, or premise-contract.json missing/invalid.

Excludes: drafting scenes, editing prose, canon changes.

## Inputs
- author idea (any form)
- craft/positioning-brief.json if present

## Procedure
1. Interview for protagonist, wound, and central conflict; do not invent silently.
2. Draft 2-3 causally grounded premise forks; let the author pick (HITL Tier 1).
3. Write books/book-01/planning/premise-contract.json.
4. Run scripts/validate_premise.py; fix until it passes.

## Outputs
- planning/premise-contract.json

## Gates
- Schema-valid premise contract
- No bestseller-probability claims (R17)

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
