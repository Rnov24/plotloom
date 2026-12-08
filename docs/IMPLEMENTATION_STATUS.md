# Implementation status vs PRD NH-PRD v1.0

Current as of 2026-12-08, commit history in git. **55 tests pass**
(`pytest -q`). Agentic-first packet/ingest is the primary path;
direct-API commands are the headless fallback.

Completed since the original slice: REV-01..10 research-alignment
revision, search_replace approval applying variants, retcon
story_valid_from inheritance, readable README + ARCHITECTURE doc,
all 18 skill reference sheets, hashing-embedding third retrieval
signal, coreference heuristic, corpus P90 calibration, synthetic
50,586-word scale validation (all gates pass, <1s total), and a
live subagent delegation run (`examples/live-delegation-run/`)
that found and fixed two real bugs (root-cause id casing, round
backup filenames).

Still not done, honestly: live-model verification of the headless
fallback (no endpoint/key configured; CLI refuses unconfigured),
a literary 50K-word novel written end to end (scale run is
synthetic), neural embeddings / BookNLP / trained reward models
(local stand-ins labelled), masterwork-calibrated P90 (corpus
calibration only), and Phase 2-4 server/studio scope (Temporal,
Postgres/pgvector/Neo4j, interactive web app, RBAC, LoRA, signed
marketplace), which needs infrastructure and product decisions.

---


Source PRD: Google Drive `0 - PENELITIAN/Novel-harness/`
(9 PRD documents extracted to `prd-source/`, 18 research reports
R01-R18 not copied). This repo implements a **Phase 1 vertical
slice**, not the full 8-week Phase 1, and nothing from Phase 2-4.
Anything not listed as done below is not done.

## Done and tested (37 tests, `pytest -q`)

| Roadmap task | What exists |
|---|---|
| ENG-101 init | Idempotent `plotloom init` scaffolding the full DATA-003 tree: AGENTS.md, CLAUDE.md shim, `.gitattributes` prose diff, `.harness/` queue/progress/decision log/cuts archive/proposals, craft/, series/bible six domains, books/book-01 planning/drafts/raw/outputs |
| ENG-102 schemas + lint | All 12 Draft 2020-12 schemas in `.schemas/`; deterministic linter: kebab naming, frontmatter + character schema, JSON artifact schema, broken wiki-links, duplicate entity ids, Tier 1 citation rules (canon must cite raw/, never planning/), world-invariant 1,500-token budget, plot DAG cycle/unknown-parent, obligation cap warning, AI-pattern markers (advisory, dialogue exempt) |
| ENG-103 write protection | `.claude/settings.json` permissions.deny for series/locked/, books/*/raw/, craft/; proposal promotion refuses Tier 0 targets. Git pre-commit hook and Hermes approval hooks: **not** implemented |
| ENG-104 index | Disposable WAL SQLite: files, chunks (250-400 word target), FTS5 BM25, bitemporal_facts, beliefs, reveals, item_ledger, dependency_edges; deterministic rebuild; staleness BFS. **FTS5-only**: no sqlite-vec dense vectors, no cross-encoder rerank |
| ENG-201 epistemic | 3-plane queries: canon_at (bitemporal, retcon-aware), belief_slice (hard learned-at filter, zero secret leak in tests), revealed_at, dramatic_irony, item_state_at |
| ENG-203 context | Bounded assembler: byte-identical static prefix (hash reported), POV belief slice, coordinate-filtered retrieval re-sorted chronologically, verbatim tail, hard token cap trimming retrieval before prefix. Token counts are estimates, not provider-exact |
| ENG-204/403 HITL | Proposal staging with schema validation, list/approve/reject CLI, draft->raw and proposal->bible promotion only on human approval, no replay, Tier 0 refused |
| ENG-301 MCP + adapters | Stdio JSON-RPC MCP server: query_bible, check_staleness, validate_schema, assemble_context, stage_proposal. Adapters: `.claude/settings.json`, `.hermes/skill-bundles/literary-pipeline.yaml`, `agents/openai.yaml`. Not yet verified inside real Hermes/Claude Code sessions |
| ENG-302/303/304 skills | SKL-001..SKL-012 as portable `.agents/skills/*/SKILL.md` (6-field frontmatter, <500 lines), each checker delegating to deep deterministic validators in `validators.py` (also `plotloom validate`): placeholder premise, HEXACO/CAPS/voice completeness, rule cost+failure mode, fabula-ordered acyclic plot, scene word-count/exposition/withheld-leak (50-word co-occurrence window), dialogue/emotion/prose metrics, ledger consistency, issue schema, freeze hash verification, line-edit gate |
| ENG-401/403 gates | max_revisions=2 breaker, STRUCTURAL_FREEZE gate blocking line edits, churn ceiling 0.15, stet-lock check, anti-oscillation decision log |

## Completion slice (2026-12-08, second pass)

Also implemented and tested: hybrid retrieval (BM25 + local TF-IDF
cosine fused by RRF k=60 with lexical rerank; TF-IDF is a sparse
stand-in, not a neural embedding), CED auditor (terminal-window
continuity error density, target <=2.5/10K, catches premature
reveals and negated canon), DOME-style 5-rule conflict check,
anti-flattening telemetry, regex pre-tagger (not BookNLP), Macro-SOP
pipeline state machine with per-stage gates, export to Markdown /
EPUB / DOCX / PDF (stdlib), static HTML dashboard, skill trust gate
(frontmatter, injection scan, hash pinning), SKL-013..018 with
validators, 100-Endings forecaster (LLM-backed, advisory), git
pre-commit Tier 0/3b hook and Hermes approval config in the scaffold.
Context assembly now also excludes the raw ledger and planning specs
from retrieval, closing a withheld-fact leak channel.

## Not done (explicitly, and why)

- Live-model verification of consolidate/critique/revise/forecast:
  no LLM endpoint/key configured in the environment. The CLI refuses
  unconfigured rather than faking output.
- Real Hermes / Claude Code session verification: adapters exist,
  no live session was run.
- ENG-404: no 50,000-word validation novel; Phase 1 exit criteria
  at novel scale remain unmeasured. The 3-chapter run is 1,640 words.
- Neural embeddings + cross-encoder rerank (TF-IDF stand-in above),
  real BookNLP daemon (regex stand-in), trained reward models.
- P90 AI-pattern list is a small advisory marker set, not calibrated
  against a masterwork corpus; English-only, per the PRD's own open
  question on Indonesian calibration.
- Phase 2-4 server/studio scope: Temporal/LangGraph durability,
  Postgres+pgvector/Neo4j scale backend, interactive web app
  (dashboard here is static HTML), multi-user RBAC, LoRA adapters,
  signed skill marketplace. These need infrastructure and product
  decisions, not just code.

## Three-chapter end-to-end run (2026-12-08)

`examples/run_three_chapters.py` builds The Harbor Ledger (3 chapters,
1,640 words) from scratch and walks 26 gates: premise, character,
world, plot, continuity, per-chapter POV context (secret absent from
belief slice in ch-01/02, present in ch-03), scene/emotion/prose/
dialogue validators, HITL promotion to raw/, evaluation, structural
freeze with scene hashes, line-edit churn/stet gate, full lint, and
future-leak search. All 26 pass; also covered by pytest. The prose
was written by Ronald for this run, not generated by an external
agent runtime, so Hermes/Claude Code session behavior is still
unverified.

## LLM consolidator + critic (2026-12-08)

OpenAI-compatible gateway (`llm.py`, env-configured, per-role model
overrides, consolidator/critic at T=0.1, writer at T=0.7) with three
CLI commands. `consolidate` extracts ADD/UPDATE/DELETE/NOOP fact
operations, deterministically rejects uncited, contradicting, or
future-knowledge operations, validates the merged ledger against
SKL-009, and stages it as a HITL proposal; canon is never mutated
directly and DELETE is a bitemporal tombstone. `critique` runs three
isolated metadata-blinded critics (plot/continuity/voice), schema-
validates and dedupes EditorialIssues, and verifies zero-diff on the
scene. `revise` loops validation + critics + writer on drafts only,
with backups per round, halting and escalating at max_revisions=2.

Verified with a fake LLM transport (7 tests): what is proven is the
deterministic validation, staging, blinding, and circuit breaker
around the model. **Not yet verified against a live model**: no LLM
endpoint/key was configured in the environment, and the CLI refuses
to run unconfigured rather than faking output. Configure
PLOTLOOM_LLM_BASE_URL / _API_KEY / _MODEL to run it live.

## Suggested next slice (in dependency order)

1. Configure an LLM endpoint and run consolidate/critique/revise/
   forecast live on the 3-chapter workspace.
2. Run inside a real Hermes/Claude Code session; fix adapter drift.
3. Scale toward the 50K-word Phase 1 exit run; only then judge
   whether TF-IDF retrieval and the regex pre-tagger suffice.
