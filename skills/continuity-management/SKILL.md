---
name: continuity-management
description: "Hydrate pre-write context and consolidate post-write canon deltas into proposals. Use before and after every scene. Excludes: prose style, premise changes."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-009"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# continuity-management (SKL-009)

## When to use
Pre-write hydration, post-write consolidation, or retcon event.

Excludes: prose style, premise changes.

## Inputs
- state-ledger.json
- bible artifacts
- scene delta

## Procedure
1. Pre-write: assemble Canon/Belief/Syuzhet slice for the POV at T_scene.
2. Post-write: extract ADD/UPDATE/DELETE/NOOP fact operations with citations.
3. Stage .harness/proposals/ for HITL; never mutate canon directly.
4. Focalized lies are not canon bugs; flag only true contradictions.

## Outputs
- context pack
- .harness/proposals/prop-*.json

## Gates
- Drafting agent has no canon write path
- Every proposal cites raw/ or locked/

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
