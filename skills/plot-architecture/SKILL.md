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
1. Use references/opening-act.md to plan the opening through the protagonist's first consequential response. In the beat sheet, identify the ordinary behavior, relationship, and stake the disruption changes.
2. Lay out event nodes with kind (baseline, attachment, inciting, escalation, aftermath, climax, resolution, other), fabula_time, syuzhet_order, causal_parents.
3. Opening contract: place a baseline or attachment node before the first inciting node in syuzhet order, showing the protagonist in an ordinary routine, one relationship in action, and the small stake the disruption will break. An inciting, escalation, or climax node may not be first without an author-approved opening_waiver (approved_by, reason) recorded in plot-graph.json—a waiver is the author's explicit choice, never the agent's convenience. The contract is order, not a fixed word count (a slow burn may spend a whole first chapter on baseline; a thriller may ground in 300 words).
4. Check the DAG is acyclic and every node is reachable from a root node.
5. For a novel, follow each thread across the middle in reading order. Note who acted offstage, where the reader last saw the thread, and how its return alters the main action or our reading of it. At the end of each arc, compare promised and delivered changes. Reserve room for the consequences of the climax before closing the volume.
6. For each major turn, use the beat sheet to name the earlier choice or condition that makes it possible, what changes at the turn, and which later choice it affects. Escalate by changing the available options, the cost of a choice, or what the reader understands. Let consequential turns have an aftermath.
7. Give each major payoff an earlier setup with a purpose in its own scene. Revisit the setup only if the return changes its meaning, raises its cost, or gives the reader needed evidence. Register formal obligations with setup_at, target_payoff_window, and camouflage_function where relevant. Keep within the existing obligation cap.
8. Trace the turning points backward from the ending. If a decisive choice, reveal, or exception needs a missing prerequisite, put it in an earlier scene. Merge or cut beats that repeat the same pressure and result. Preserve quiet beats that deepen attachment, provide recovery, or change what the reader notices.
9. Use references/narrative-choices.md for a pivotal turn. Compare who causes it or when the reader understands it. Record the chosen version and its effect in the beat sheet.
10. Across adjacent beats, check for repeated scene functions and emotional intensity. Vary among discovery, competence, intimacy, negotiation, aftermath, and other functions that serve this book. Track what the reader has grounds to expect and where the promise changes or pays off.
11. Group beats that belong in one scene into a scene spec. Use the initial beat_type for a one-shot and mark the final scene of a complete work with story_end: true. Use goal for the POV's immediate aim, conflict for the specific friction, and outcome for the local change that carries forward. Include only the setup or payoff the writer can portray at that point.
12. Run scripts/validate_plot_dag.py.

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
