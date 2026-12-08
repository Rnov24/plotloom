---
name: series-recap-and-retcon
description: "Spoiler-free recaps and non-destructive retcons across books. Use at book boundaries or on retcon. Excludes: unapproved canon changes, spoilers."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-018"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# series-recap-and-retcon (SKL-018)

## When to use
New book starting, or canon must change.

Excludes: unapproved canon changes, spoilers.

## Inputs
- state-ledger.json
- dependency edges

## Procedure
1. Recap only facts revealed to the reader so far.
2. For a retcon, compute the dependency blast radius first.
3. Stage everything as proposals for human approval.
4. Run scripts/check_retcon.py.

## Outputs
- recap.md
- retcon proposals

## Gates
- No spoilers in recap
- Blast radius reported before approval

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
