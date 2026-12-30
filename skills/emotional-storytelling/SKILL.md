---
name: emotional-storytelling
description: "Shape emotional beats through voice, action, sensation, or direct admission. Use when craft_flags.high_emotion or a climax reads flat. Excludes: plot causality, continuity facts."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-007"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# emotional-storytelling (SKL-007)

## When to use
high_emotion scene, or flat-climax audit.

Excludes: plot causality, continuity facts.

## Inputs
- scene spec appraisal vector
- character psych engine

## Procedure
1. Name the appraisal (goal relevance, congruence, agency, coping, norm fit).
2. Use the language of this POV. Try direct admission, sensory detail, or avoidance and keep what reveals the most here.
3. Vary intensity across the full range, including low intensity; warm or neutral ordinary beats are allowed and required for contrast.

## Outputs
- emotion audit notes / conditional reference sheet

## Gates
- No plot-structure changes from this skill

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
