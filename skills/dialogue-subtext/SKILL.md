---
name: dialogue-subtext
description: "Audit or support dialogue so lines carry subtext and physical beats. Use when craft_flags.dialogue_dominant or in audit mode. Excludes: standalone dialogue rewrites detached from beats."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-006"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# dialogue-subtext (SKL-006)

## When to use
dialogue_dominant scene, or standalone dialogue audit.

Excludes: standalone dialogue rewrites detached from beats.

## Inputs
- draft scene
- character voice registers

## Procedure
1. Each exchange must change information, power, or relationship; low-stakes exchanges that build attachment or reveal routine are exempt from change-or-cut.
2. Use a gesture when it changes how a line reads or clarifies who acts. Let a quick exchange run without stage directions when voices are clear.
3. Check each speaker against voice_register and prohibitions.

## Outputs
- dialogue audit notes / conditional reference sheet

## Gates
- No standalone dialogue rewrite detached from beats

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
