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
1. Define the rules that constrain choices in this story. For each invariant, record the rule, who bears its cost, and what happens when it fails. Establish any exception the plot relies on before it resolves a problem.
2. Keep world-invariants.json under the 1,500-token always-active budget.
3. For each key place, show how people get through an ordinary day. Pick a routine, a material constraint such as travel time or scarce labor, and someone who controls access. Give people with different stakes different ways to deal with the same rule.
4. Choose the first scene where each important rule changes what someone can do. Reveal it through an attempt, a transaction, or a consequence the POV can witness. Keep history and specialist detail in the relevant bible entry for use when the story calls for it.
5. For groups that affect the story, plan what they do this week if the protagonist stays home. Link that action to work, resources, custom, or internal disagreement. Reveal its consequences through what reaches the POV.
6. Run scripts/check_world_budget.py.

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
