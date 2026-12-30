---
name: developmental-editing
description: "Macro structural revision via AST ops on an isolated branch, ending in STRUCTURAL_FREEZE sign-off. Excludes: sentence polish, line edits."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-011"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# developmental-editing (SKL-011)

## When to use
Editorial roadmap flags P1 macro issues, or line editing escalates.

Excludes: sentence polish, line edits.

## Inputs
- editorial issues
- plot graph
- drafts

## Procedure
1. Work on branch pass/01-dev; propose MOVE/MERGE/DELETE/SPLIT ops.
2. Find the earliest repair for an unearned turn. Check for a missing motive, a world constraint the reader has yet to encounter, or a consequence skipped between scenes. Trace any proposed move through what the POV and reader will know at the new position.
3. Archive cuts in .harness/cuts_archive.md; honor locked beats.
4. Re-sync continuity; blind A/B pre vs post (advisory in literary mode).
5. On HITL approval emit structural-signoff.json with scene hashes.

## Outputs
- revision proposals
- planning/structural-signoff.json

## Gates
- No sentence-level polish here
- Freeze is one-way

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
