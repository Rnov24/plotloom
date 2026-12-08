# Plotloom workspace

Artifact-based novel production. Canon lives in Git-tracked
Markdown/YAML/JSON; the SQLite index in .index/ is disposable.

## Authority tiers (never violate)
- Tier 0 read-only: AGENTS.md, craft/, series/locked/
- Tier 1 canon: series/bible/ — change only via .harness/proposals/
  with human approval. Every canon assertion cites books/*/raw/
  or a locked axiom. Never cite planning/.
- Tier 2 plans: books/*/planning/ — agent read-write, schema-valid.
- Tier 3a drafts: books/*/drafts/ — single-writer.
- Tier 3b accepted prose: books/*/raw/ — read-only once promoted.

## Working rules
- At most 3 active skills per turn (.agents/skills/, SKL-001..012).
- Drafting context is bounded (<=32K-64K tokens) and POV-filtered:
  Belief[POV] only, never raw Canon_True, never future chapters.
- max_revisions = 2, then escalate to the human. Do not loop.
- Line editing is blocked until planning/structural-signoff.json
  has structure_locked: true. Respect stet locks; churn <= 0.15.
- Scores are diagnostic. Never claim a bestseller probability.

## Orchestration (agentic-first)
You are the Chief Author. Delegate, do not do everything yourself:
- Scene drafting/revision: one scene-writer subagent per scene,
  packet from `plotloom packet . scene-writer <draft> --spec <spec>`.
- Critique: plot-critic, continuity-auditor, voice-critic in
  parallel, isolated, metadata-blinded. They never see each other.
- After a scene: consolidator subagent proposes fact operations.
- Subagent definitions live in .claude/agents/ (Hermes: .hermes/).
- Every subagent result returns through `plotloom ingest`, which
  runs the deterministic gates. Canon promotion stays human-gated.
- Direct-API commands (consolidate/critique/revise) are the headless
  fallback for CI, not the primary path. See .harness/DELEGATION.md.

## Commands
- plotloom lint <workspace>
- plotloom index <workspace>
- plotloom search <workspace> "<query>" --until book-01/ch-05
- plotloom context <workspace> --pov char-x --at book-01/ch-01
- plotloom review <workspace> list|approve|reject
