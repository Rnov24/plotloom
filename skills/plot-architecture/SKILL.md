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
1. Lay out event nodes with kind (baseline, attachment, inciting, escalation, aftermath, climax, resolution, other), fabula_time, syuzhet_order, causal_parents.
2. Opening contract: place a baseline or attachment node before the first inciting node in syuzhet order, showing the protagonist in an ordinary routine, one relationship in action, and the small stake the disruption will break. An inciting, escalation, or climax node may not be first without an author-approved opening_waiver (approved_by, reason) recorded in plot-graph.json—a waiver is the author's explicit choice, never the agent's convenience. The contract is order, not a fixed word count (a slow burn may spend a whole first chapter on baseline; a thriller may ground in 300 words).
3. Check the DAG is acyclic and every node is reachable from a root node.
4. Register Chekhov obligations; at most 4 active subplots per arc.
5. Run scripts/validate_plot_dag.py.

## Outputs
- planning/plot-graph.json
- planning/beat-sheet.json
- series/bible/threads/obligations.json

## Gates
- Acyclic causal DAG
- Opening contract satisfied (baseline/attachment before inciting, or explicit author opening_waiver)
- Obligations capped and scheduled

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
