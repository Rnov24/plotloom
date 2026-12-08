---
name: scene-writing
description: "Draft one scene in a single unified pass from its scene spec and bounded POV context. Use per queued scene. Excludes: canon promotion, structural changes, critique."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-005"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# scene-writing (SKL-005)

## When to use
Scene spec queued in .harness/scene_queue.json.

Excludes: canon promotion, structural changes, critique.

## Inputs
- scene-spec YAML
- assembled Tier 0 context (plotloom context)

## Procedure
1. Hydrate context; load at most 2 conditional reference sheets (<=1,500 tokens).
2. Draft complete prose in one pass: hook/orient/connect under 150 words, time/space anchor in first 2 sentences, no exposition block over 120 words.
3. Never reveal a withheld_fact_id or anything outside Belief[POV].
4. Write drafts/ch-XX/sc-YY-<slug>.md; append the scene delta to the scratchpad.
5. Run scripts/check_scene_card_compliance.py.

## Outputs
- books/*/drafts/ch-*/sc-*.md
- scene delta (scratchpad)

## Gates
- Word count within +/-15% of target
- Zero withheld-fact leaks
- Single writer only

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
