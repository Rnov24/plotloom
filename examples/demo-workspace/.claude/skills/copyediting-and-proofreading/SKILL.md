---
name: copyediting-and-proofreading
description: "Mechanical correctness pass after line editing sign-off. Use last, before export. Excludes: voice rewrites, structural edits."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-015"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# copyediting-and-proofreading (SKL-015)

## When to use
Line editing converged and approved.

Excludes: voice rewrites, structural edits.

## Inputs
- frozen prose
- craft/style-sheet.md

## Procedure
1. Fix spelling, punctuation, consistency of names and numbers.
2. Never change voice, dialect, or structure here.
3. Run scripts/check_copyedit.py.

## Outputs
- copyedit proposals

## Gates
- No structural or voice changes

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
