---
name: genre-positioning-and-tropes
description: "Position the book against genre contracts and trope expectations. Use after ideation, before drafting. Excludes: bestseller probability claims."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-013"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# genre-positioning-and-tropes (SKL-013)

## When to use
Premise complete; positioning brief missing or stale.

Excludes: bestseller probability claims.

## Inputs
- premise-contract.json
- craft/positioning-brief.json

## Procedure
1. Name the persona cluster (commercial or literary) honestly.
2. List BISAC categories and comp titles that actually comp.
3. State which tropes are honored, subverted, or refused.
4. Write reader_promise in the author's terms. Name the experience the opening offers and what later chapters should develop or deliver. Sanity-check it against the premise and the author's intended genre.
5. Run scripts/check_positioning.py.

## Outputs
- craft/positioning-brief.json

## Gates
- No bestseller probability claims
- Comps must be real books

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
