---
name: plot-architecture
description: "Build the fabula DAG, syuzhet order, beat sheet, and obligations. Use after ideation, character, and world basics. Excludes: prose drafting, line edits."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-004"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# plot-architecture (SKL-004)

## When to use
SKL-001..003 validated (relaxed for purely introspective works).

Excludes: prose drafting, line edits.

## Inputs
- premise-contract.json
- character sheets
- world invariants

## Procedure
1. Lay out event nodes with fabula_time, syuzhet_order, causal_parents.
2. Check the DAG is acyclic and every node is reachable from an inciting event.
3. Register Chekhov obligations; at most 4 active subplots per arc.
4. Run scripts/validate_plot_dag.py.

## Outputs
- planning/plot-graph.json
- planning/beat-sheet.json
- series/bible/threads/obligations.json

## Gates
- Acyclic causal DAG
- Obligations capped and scheduled

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
