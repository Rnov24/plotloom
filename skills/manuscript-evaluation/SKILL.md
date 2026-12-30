---
name: manuscript-evaluation
description: "Evaluate a draft arc with deterministic gates plus isolated, metadata-blinded critics. Use at chapter/arc boundaries. Excludes: rewriting prose, canon mutation."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-010"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# manuscript-evaluation (SKL-010)

## When to use
Chapter or arc draft complete.

Excludes: rewriting prose, canon mutation.

## Inputs
- drafts/ or raw/ prose
- obligations
- state ledger

## Procedure
1. Run Layer 1 gates first (schema, wiki-lint, P90 pattern linter).
2. Run isolated critics (plot, continuity, voice) blinded to author/date metadata; critics must check grounding and attachment before conflict (missing grounding is a Major issue unless waived by the author). At chapter or arc scale, trace major turns to their earliest visible setup, check which choices changed after a turn, and cite any repeated beats or missing aftermath that weaken the effect.
3. Use plot-architecture/references/narrative-choices.md to compare turns across the supplied pages. Cite a repeated solution only if it weakens the intended effect.
4. For a complete work, compare the first and last paragraphs. Trace the main promise through the middle to its payoff or deliberate ambiguity. Cite the point where a thread stalls or a resolution needs earlier support. Never require another hook at story_end.
5. For an opening act, read from the first page through the first consequential response using the review questions in plot-architecture/references/opening-act.md. Check reader-visible evidence of the relationship, the disruption's cost, and why the protagonist takes that next step.
6. Emit typed EditorialIssue objects linked by root_cause_id; absence evidence naming the position (e.g., no ordinary-life scene before word N) is valid for missing grounding as the one exception to verbatim-quote evidence.
7. Scores are diagnostic only; never a bestseller probability.

## Outputs
- .harness/editorial_issues.jsonl

## Gates
- Zero-diff: evaluation never edits prose
- max_revisions = 2 circuit breaker

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
