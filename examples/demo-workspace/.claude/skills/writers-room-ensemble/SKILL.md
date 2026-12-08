---
name: writers-room-ensemble
description: "Simulate character proposals in isolation, then let the single writer draft. Use for complex ensemble scenes. Excludes: single-writer prose drafting."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-017"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# writers-room-ensemble (SKL-017)

## When to use
Scene flagged complexity: ensemble.

Excludes: single-writer prose drafting.

## Inputs
- character sheets
- scene spec

## Procedure
1. Each character specialist proposes actions in isolation.
2. Chief author picks; the single writer drafts unified prose.
3. Never let ensemble workers write prose directly.
4. Run scripts/check_ensemble.py.

## Outputs
- ensemble-proposals.json

## Gates
- Single-writer rule holds
- Simulation caps respected

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
