---
name: line-editing
description: "Voice-preserving minimal-diff line edits after STRUCTURAL_FREEZE. Blocked until structure_locked is true. Excludes: structural changes, full-passage rewrites."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-012"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# line-editing (SKL-012)

## When to use
structural-signoff.json exists with structure_locked: true.

Excludes: structural changes, full-passage rewrites.

## Inputs
- frozen drafts
- style sheet
- stet locks

## Procedure
1. Paragraph-scoped SEARCH/REPLACE, 2-3 variants, minimal churn.
2. Respect stet_lock spans absolutely; churn ratio must stay <= 0.15.
3. Log every decision in decision_log.jsonl (anti-oscillation).

## Outputs
- line-edit proposals

## Gates
- Blocked when structure not locked
- Churn <= 0.15
- Zero stet violations

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
