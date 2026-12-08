# Plotloom PRD (trimmed, skill-based)

Supersedes the Novel-Harness PRD set in `prd-source/` (kept as
research history). Decision 2026-12-08: Plotloom is a plug-and-play
skill pack for agentic coding hosts, not a platform.

## Problem

Long novels break LLM writers three ways: they forget canon, they
leak secrets a POV character cannot know yet, and their prose voice
drifts under revision. A bigger prompt fixes none of these.

## Product

One entry skill (`plotloom`) that routes to 18 craft skills and 7
subagent roles, installed into the author's project, plus a small
deterministic CLI that owns the gates. The host agent (Claude Code,
Codex, Hermes, any agentskills.io runtime) is the model. Skills
never call a model API.

Install: `plotloom install . --target claude|codex|all`, safe to
re-run, never touches canon or drafts on re-install.

## In scope

- Entry router skill with command playbooks: init, plan, write,
  critique, consolidate, review, audit, export, doctor.
- 18 craft skills (SKL-001..018), each `SKILL.md` + `references/`
  sheet + deterministic checker in `scripts/` + `agents/openai.yaml`.
- 7 subagent roles: scene-writer, plot-critic, continuity-auditor,
  voice-critic, consolidator, developmental-editor, line-editor.
- Bounded delegation packets (`plotloom packet`) and gated ingest
  (`plotloom ingest`): POV-filtered writer context, blinded critics.
- Artifact workspace: Git-tracked Markdown/YAML/JSON canon,
  authority tiers, HITL proposal queue, disposable SQLite index.
- Deterministic gates: lint, schemas, epistemic memory
  (Canon/Belief/Syuzhet), CED/DOME audit, editorial freeze/churn/
  stet, skill trust hashes, export to MD/EPUB/DOCX/PDF.
- MCP stdio tools for hosts that prefer tool calls over shell.

## Out of scope (removed)

Web studio and dashboard, server backend, Temporal/LangGraph
durability, Postgres/pgvector/Neo4j, multi-user RBAC, LoRA
adapters, signed skill marketplace, direct-API LLM commands,
ending forecasts, trained reward models, bestseller scoring.
Neural embeddings and BookNLP remain labelled local stand-ins
(hashing embeddings, regex pre-tagger) until a host provides them.

## Invariants

At most 3 active skills per turn. Canon changes only through
proposals with author approval citing accepted prose. Writer sees
Belief[POV] only. max_revisions = 2, then escalate. Line editing
waits for STRUCTURAL_FREEZE; churn at most 0.15; stet absolute.

## Proof

Three-chapter end-to-end run, live subagent delegation run with a
gate rejection and revision, synthetic 50,586-word scale validation.
See `examples/` and `docs/IMPLEMENTATION_STATUS.md`.
