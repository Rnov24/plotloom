# Implementation status vs PRD NH-PRD v1.0 (2026-12-08)

Source PRD: Google Drive `0 - PENELITIAN/Novel-harness/`
(9 PRD documents extracted to `prd-source/`, 18 research reports
R01-R18 not copied). This repo implements a **Phase 1 vertical
slice**, not the full 8-week Phase 1, and nothing from Phase 2-4.
Anything not listed as done below is not done.

## Done and tested (10 tests, `pytest -q`)

| Roadmap task | What exists |
|---|---|
| ENG-101 init | Idempotent `novel-harness init` scaffolding the full DATA-003 tree: AGENTS.md, CLAUDE.md shim, `.gitattributes` prose diff, `.harness/` queue/progress/decision log/cuts archive/proposals, craft/, series/bible six domains, books/book-01 planning/drafts/raw/outputs |
| ENG-102 schemas + lint | All 12 Draft 2020-12 schemas in `.schemas/`; deterministic linter: kebab naming, frontmatter + character schema, JSON artifact schema, broken wiki-links, duplicate entity ids, Tier 1 citation rules (canon must cite raw/, never planning/), world-invariant 1,500-token budget, plot DAG cycle/unknown-parent, obligation cap warning, AI-pattern markers (advisory, dialogue exempt) |
| ENG-103 write protection | `.claude/settings.json` permissions.deny for series/locked/, books/*/raw/, craft/; proposal promotion refuses Tier 0 targets. Git pre-commit hook and Hermes approval hooks: **not** implemented |
| ENG-104 index | Disposable WAL SQLite: files, chunks (250-400 word target), FTS5 BM25, bitemporal_facts, beliefs, reveals, item_ledger, dependency_edges; deterministic rebuild; staleness BFS. **FTS5-only**: no sqlite-vec dense vectors, no cross-encoder rerank |
| ENG-201 epistemic | 3-plane queries: canon_at (bitemporal, retcon-aware), belief_slice (hard learned-at filter, zero secret leak in tests), revealed_at, dramatic_irony, item_state_at |
| ENG-203 context | Bounded assembler: byte-identical static prefix (hash reported), POV belief slice, coordinate-filtered retrieval re-sorted chronologically, verbatim tail, hard token cap trimming retrieval before prefix. Token counts are estimates, not provider-exact |
| ENG-204/403 HITL | Proposal staging with schema validation, list/approve/reject CLI, draft->raw and proposal->bible promotion only on human approval, no replay, Tier 0 refused |
| ENG-301 MCP + adapters | Stdio JSON-RPC MCP server: query_bible, check_staleness, validate_schema, assemble_context, stage_proposal. Adapters: `.claude/settings.json`, `.hermes/skill-bundles/literary-pipeline.yaml`, `agents/openai.yaml`. Not yet verified inside real Hermes/Claude Code sessions |
| ENG-302/303/304 skills | SKL-001..SKL-012 as portable `.agents/skills/*/SKILL.md` (6-field frontmatter, <500 lines) each with a deterministic PEP 723 checker script. Checkers are shallow (existence/JSON/emptiness); deep per-skill validators are **not** done |
| ENG-401/403 gates | max_revisions=2 breaker, STRUCTURAL_FREEZE gate blocking line edits, churn ceiling 0.15, stet-lock check, anti-oscillation decision log |

## Not done (explicitly)

- ENG-202 dense/hybrid RAG: no embeddings, no RRF, no cross-encoder,
  no contextual chunk headers beyond a coordinate header.
- ENG-402 evaluation: no ConStory-Checker CED auditor, no DOME
  conflict analyzer, no metadata-blinded LLM critic runner.
- ENG-404: no 50,000-word validation novel; Phase 1 exit criteria
  (CED <= 2.5/10K, cross-runtime run, churn on real edits) unmeasured.
- No LLM gateway / heterogeneous routing (FR-036/056), no async
  sleep-time consolidator (extraction is manual/skill-driven), no
  Macro-SOP state machine beyond the queue file and revision breaker.
- P90 AI-pattern list is a small advisory marker set, **not**
  calibrated against a masterwork corpus; English-only, per the
  PRD's own open question on cross-lingual calibration.
- Phase 2-4 entirely: web dashboard, Temporal/LangGraph, BookNLP,
  export EPUB/DOCX/PDF, scale backend, SKL-013..018, studio features.

## Suggested next slice (in dependency order)

1. Deep skill validators (premise/character/world/plot/scene) so
   SKL-001..005 gates are real, then a 3-chapter end-to-end run
   with a real agent runtime to shake out the workflow.
2. LLM consolidator + critic runner behind the existing proposal
   queue (keeps HITL intact), with max_revisions enforced by CLI.
3. Dense retrieval only if BM25 recall proves insufficient on the
   test novel; measure before adding sqlite-vec.
