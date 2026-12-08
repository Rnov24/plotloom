---
name: epistemic-syuzhet-scheduler
description: "Schedule reader reveals against character knowledge for dramatic irony. Use after plot architecture. Excludes: prose drafting."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-014"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# epistemic-syuzhet-scheduler (SKL-014)

## When to use
Plot graph validated; reveals unscheduled.

Excludes: prose drafting.

## Inputs
- plot-graph.json
- state-ledger.json

## Procedure
1. Order reveals so the reader learns key facts before or after the POV on purpose, never by accident.
2. Check no reveal precedes the fact being true.
3. Run scripts/check_syuzhet.py.

## Outputs
- state-ledger.json reveals (proposal)

## Gates
- Reveal order is intentional and documented

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
