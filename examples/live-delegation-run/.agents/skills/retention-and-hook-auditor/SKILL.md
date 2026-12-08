---
name: retention-and-hook-auditor
description: "Audit chapter endings and openings for reader retention hooks. Use at chapter boundaries. Excludes: canon facts, prose rewrites."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-016"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# retention-and-hook-auditor (SKL-016)

## When to use
Chapter draft complete.

Excludes: canon facts, prose rewrites.

## Inputs
- chapter prose

## Procedure
1. Check the final paragraph opens a question, threat, or promise.
2. Check the opening re-anchors time, place, and POV quickly.
3. Run scripts/check_hooks.py.

## Outputs
- hook audit notes

## Gates
- Diagnostic only; no retention guarantees

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
