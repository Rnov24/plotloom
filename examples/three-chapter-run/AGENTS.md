# Novel-Harness workspace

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

## Commands
- novel-harness lint <workspace>
- novel-harness index <workspace>
- novel-harness search <workspace> "<query>" --until book-01/ch-05
- novel-harness context <workspace> --pov char-x --at book-01/ch-01
- novel-harness review <workspace> list|approve|reject
