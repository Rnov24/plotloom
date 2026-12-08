# Plotloom architecture

This document explains how the code is organized, which invariants
must never break, and where to make common changes. For what is
implemented vs not, see `IMPLEMENTATION_STATUS.md`. For the product
story, see the README.

## One-sentence design

Agents propose, deterministic code validates, humans promote.

Everything else follows from that. The LLM-facing surface (skills,
subagents, packets) is deliberately separated from the judging
surface (validators, gates, lint, audit), and both are separated
from the authority surface (proposals, tiers, approval). A change
that lets an agent skip a gate or write canon directly is a bug,
even if it makes a demo smoother.

## Layers

```text
Host agent (Chief Author)          Claude Code / Hermes / Codex / Muse
  │  packet / ingest (CLI or MCP)
  ▼
Delegation layer                   agents.py, scaffold.py, skills.py
  │  bounded packets, isolated roles, ≤3 skills per turn
  ▼
Deterministic gates                validators.py, editorial.py, lint.py,
  │                                audit.py, trust.py, proposals.py
  ▼
Workspace files (source of truth)  bible · planning · drafts · raw
  │  derived, disposable
  ▼
Index                              indexer.py (SQLite WAL + FTS5),
                                   retrieval.py (BM25 + TF-IDF + RRF)
```

The headless API path (`llm.py`, `consolidator.py`, `critic.py`,
`revision.py`, `forecast.py`) is a fallback for CI and scripts. It
reuses the same validation functions as the agentic path, so the two
can never drift apart in what they accept.

## Invariants

These are enforced in code and covered by tests. Do not weaken them
without updating the tests and this list in the same commit.

1. **No agent writes canon.** `series/bible/**` is denied in Claude
   Code settings, the pre-commit hook, and Hermes approval config.
   Canon changes are proposals citing `books/*/raw/` or
   `series/locked/`, approved by a human (`proposals.py`).
2. **POV context cannot leak.** The context assembler excludes the
   raw ledger and planning files from retrieval; the belief slice is
   the only epistemic channel (`context.py`). Search is
   coordinate-filtered so future chapters are invisible.
3. **The writer writes prose, not JSON.** Scene-writer output is
   unconstrained Markdown (Part 0). Structured extraction is a
   separate low-temperature step (Part 1). Forcing prose through a
   JSON wrapper measurably degrades it (REV-01).
4. **Line edits are surgical.** SEARCH/REPLACE variants with unique
   anchors, churn ≤ 0.15, zero stet violations, staged for human
   variant selection. Full-passage rewrites are rejected (REV-02).
5. **History is bitemporal.** Fact UPDATE tombstones the old row and
   appends a new one. Retcons inherit the original
   `story_valid_from`; temporal transitions start at the scene
   coordinate (`consolidator.py`, `epistemic.canon_at`).
6. **Critics are isolated and blinded.** Separate calls/packets, no
   author/date/draft metadata, no visibility into each other,
   zero-diff on the scene (`critic.py`).
7. **Revision loops terminate.** `max_revisions = 2`, then escalate
   to the human. The counter lives in `.harness/scene_queue.json`
   and is enforced on both the agentic and headless paths.
8. **The index is disposable.** Delete `.index/` and rebuild; files
   are the truth. Nothing important may live only in SQLite.
9. **No bestseller claims.** Positioning and evaluation code refuse
   probability/score outputs. Diagnostic signals only.

## Skill architecture

18 skills (SKL-001..018) live as data in `skills.py` and render to
portable `.agents/skills/<name>/` folders: `SKILL.md` with 6-field
frontmatter (AAIF space-delimited `allowed-tools`, Skill++
`Excludes:` negative triggers), a PEP 723 checker in `scripts/`
(exit 0 pass, 1 schema/runtime, 2 usage, 3 domain violation,
`--dry-run` supported), and conditional craft sheets in
`references/` for dialogue, emotion, plot traditions, and
AI-pattern governance.

Routing is progressive: descriptions first, body on trigger,
reference sheets only when scene `craft_flags` demand them, at most
3 active skills and 2 sheets per turn. Checkers delegate to
`validators.py`, so skill gates and CLI gates are one code path.
`trust.py` hash-pins SKILL.md files and scans for injection
patterns. Subagent roles in `agents.py` map to narrow skill sets;
widening a role's skills widens its blast radius, so treat that as
an architecture change, not a config tweak.

## Data model in brief

- **Coordinates** address story position: `book-01/ch-03/sc-01`.
  Paths encode coordinates with tier directories in between
  (`books/book-01/raw/ch-03/sc-01-notebook.md`); `indexer.py` parses
  labels independently so tiers never break addressing.
- **State ledger** (`series/bible/state-ledger.json`) holds facts,
  beliefs, reveals, and item states. `epistemic.py` answers three
  questions: what is true at a coordinate (`canon_at`), what a
  character holds (`belief_slice`), and what the reader has seen
  (`revealed_at`). The gap between them is dramatic irony, and the
  harness measures it instead of flattening it.
- **Proposals** (`.harness/proposals/prop-*.json`) are the only door
  into canon and accepted prose. Payload files (merged ledgers) live
  beside them but are not proposals; `list_proposals` filters by
  shape, not just filename.
- **Pipeline state** (`.harness/pipeline.json`) tracks stage, mode
  (architect/gardener), book, stall counter, and target length.
  Gates must pass to advance; gardener mode relaxes the plot-graph
  gate until `pivot-to-architect` freezes extracted entities.

## Where do I change X?

| Change | File(s) |
| --- | --- |
| Add or edit a skill | `skills.py` (definition tuple), `validators.py` (its gate), regenerate examples |
| Add a subagent role | `agents.py` `ROLES` + packet/ingest branches; scaffold picks it up automatically |
| Tighten a quality gate | `validators.py` or `editorial.py`; add a test in `tests/test_validators.py` |
| Change context contents | `context.py`; keep the prefix cache-stable and leak-free |
| Change canon rules | `proposals.py` + scaffold deny lists + hook; update invariant tests |
| Add a CLI command | `cli.py`; mirror in `mcp_server.py` if agents need it |
| Change export formats | `export.py` (stdlib only, by design) |
| Tune audit thresholds | `audit.py` (CED target, DOME rules) |

After any scaffold or skill change, regenerate the examples so the
repo never ships stale generated files:

```sh
.venv/bin/python examples/run_three_chapters.py
.venv/bin/plotloom export examples/three-chapter-run
.venv/bin/plotloom dashboard examples/three-chapter-run
.venv/bin/plotloom trust examples/three-chapter-run --pin
rm -rf examples/demo-workspace
.venv/bin/plotloom init examples/demo-workspace --title "The Harbor Ledger"
rm -rf examples/*/.index
.venv/bin/pytest -q
```

## Testing philosophy

Tests verify the deterministic shell around non-deterministic
agents: validation, staging, blinding, leak-freedom, circuit
breakers, and approval semantics, using a fake LLM transport.
`tests/test_revisions.py` maps one-to-one to the REV-01..10
research-alignment brief. A test that only checks "the model said
something plausible" is not accepted here; assert on state, files,
and gate outcomes instead.

## Known stand-ins (labelled, not hidden)

- TF-IDF stands in for neural embeddings in hybrid retrieval.
- A regex pre-tagger stands in for a BookNLP daemon.
- AI-pattern markers are a small advisory English list, not a
  P90-calibrated masterwork model.
- The dashboard is static HTML, not an interactive studio.

Each stand-in sits behind the same interface its real replacement
will use, so upgrading it does not change callers.
