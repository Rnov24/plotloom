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
1. Check the opening re-anchors time, place, and POV quickly; at book or arc starts, openings ground the reader in ordinary life and relationship before they hook with the major problem (order, not a fixed word count).
2. Check opening-chapter reveal budget: at most one major revelation per opening chapter until attachment is established.
3. Check recovery pacing: after a crisis chapter, the next chapter carries an aftermath or attachment beat before new major escalation, unless explicitly waived by the author (never agent convenience).
4. When story_end is true, check the central payoff and final impression even for a serial finale. Otherwise follow the continuing chapter guidance below.
5. For continuing chapters, read the ending and identify what the reader carries forward, with a quote and its effect. For a serial chapter, confirm that a pending desire, question, consequence, or promise earns the next installment. Quiet turns qualify when the text gives them weight.
6. Run scripts/check_hooks.py with --spec <spec>.

## Outputs
- hook audit notes

## Gates
- Opening contract enforced at book/ch-01 starts (baseline/attachment before inciting/escalation/climax, or explicit author opening_waiver)
- Serial endings receive an editorial review of what carries forward
- No retention guarantees beyond structural gates

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
