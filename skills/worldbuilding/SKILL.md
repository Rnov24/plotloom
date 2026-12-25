---
name: worldbuilding
description: "Define world invariants, places, rules with costs and failure modes. Use post-premise or just-in-time for a scene entity. Excludes: character arcs, dialogue."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-003"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# worldbuilding (SKL-003)

## When to use
Post-ideation setup, or a scene needs a new entity.

Excludes: character arcs, dialogue.

## Inputs
- premise-contract.json
- series/locked/world-invariants.json

## Procedure
1. State each rule with its cost and failure mode (Sanderson).
2. Keep world-invariants.json under the 1,500-token always-active budget.
3. Key places get a lived routine as well as sensory anchors and travel-time constraints.
4. Run scripts/check_world_budget.py.

## Outputs
- series/locked/world-invariants.json (proposal)
- series/bible/places/loc-*.md

## Gates
- Invariants within token budget
- No rule without a cost

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
