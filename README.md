# Plotloom

**A novel-writing harness for AI agents that cannot forget, leak, or
quietly rewrite your canon.**

Plotloom treats a novel as a versioned repository. Canon lives in
Git-tracked Markdown/YAML/JSON files. AI agents draft, critique, and
propose changes inside strict boundaries. Deterministic code checks
their work. Only a human promotes a draft to accepted prose or a
proposal to canon.

It works with agentic tools you already use (Claude Code, Hermes,
Codex, Muse, Antigravity/agy) through portable skills, subagent
definitions, a CLI, and an MCP server. No agent writes canon
directly. Ever.

---

## The problem

Ask a chatbot to help write a 100,000-word novel and three things
break, usually silently:

1. **It forgets.** By chapter 20 the model no longer knows who
   promised what in chapter 3, which objects exist, or what the
   protagonist has actually learned. Continuity errors compound.
2. **It leaks.** The model knows the murderer's identity from your
   outline, so the POV character starts acting on knowledge they
   should not have yet. Dramatic irony dies.
3. **It drifts.** Every rewrite pass sands off your voice a little.
   Full-passage "improvements" replace your sentences with generic
   ones, and there is no record of what changed or why.

Long-context windows do not fix this. The issue is not memory size,
it is the absence of structure: no distinction between what is true,
what a character believes, and what the reader has been shown; no
gates between a suggestion and your manuscript; no audit trail.

## What Plotloom does about it

| Failure | Plotloom mechanism |
| --- | --- |
| Forgetting | Canon as files: story bible, obligations, and a bitemporal state ledger (facts, beliefs, reveals, item states), indexed in disposable SQLite with full-text search |
| Leaking | Three-plane epistemic memory: `Canon_True` vs `Belief[character]` vs `Syuzhet_Revealed`. The writer's context pack contains only what the POV character knows at that coordinate |
| Drift | Surgical `SEARCH/REPLACE` line edits with a churn ceiling, stet locks, and stylometric drift checks. Full rewrites are refused |
| Silent canon changes | Tiered authority. Agents propose; humans approve. Canon promotion must cite accepted prose |
| Endless revision loops | `max_revisions = 2` circuit breaker, then escalate to the human |
| Critics copying each other | Three isolated, metadata-blinded critics (plot, continuity, voice) that never see each other |
| Prose degraded by JSON | Dual-part handoff: the writer returns unconstrained Markdown; structured extraction happens separately at low temperature |

What Plotloom deliberately does **not** do: predict bestseller
probability, score your book, or auto-approve anything. Those claims
do not survive contact with evidence, so the harness refuses to make
them.

## How it works

```text
                    ┌─────────────────────────────────────────┐
                    │  You (human)                            │
                    │  approve canon · accept prose · decide  │
                    └──────────────▲──────────────────────────┘
                                   │ proposals (HITL queue)
┌──────────────┐   packet   ┌──────┴───────┐   ingest   ┌────────────────┐
│ Chief Author │ ─────────► │  Subagents   │ ─────────► │ Deterministic  │
│ (host agent) │            │ writer       │            │ gates          │
│              │ ◄───────── │ 3 critics    │            │ lint · schema  │
└──────────────┘   result   │ consolidator │            │ epistemic · CED│
                            │ editors      │            └───────┬────────┘
                            └──────────────┘                    │
                                              workspace files (Git)
                                              bible · drafts · raw
```

The host agent is the **Chief Author**. It does not do everything
itself; it delegates bounded packets to isolated subagents:

- **scene-writer** drafts one scene from a POV-filtered context pack
  and returns raw Markdown prose.
- **plot-critic, continuity-auditor, voice-critic** review in
  parallel, blinded to author/date metadata and to each other.
- **consolidator** extracts fact operations from a finished scene.
  It proposes; it never writes canon.
- **developmental-editor** proposes structural moves before the
  structure is frozen. **line-editor** proposes surgical variants
  after the freeze.

Every result returns through `plotloom ingest`, which runs the same
deterministic gates regardless of which agent produced it. A scene
moves `drafts/ → raw/` (accepted) only on your approval. A fact
enters the story bible only on your approval, citing accepted prose.

Authority tiers keep everyone honest:

- **Tier 0, read-only:** `AGENTS.md`, `craft/`, `series/locked/`
- **Tier 1, canon:** `series/bible/` — proposal + human approval only
- **Tier 2, planning:** outlines, specs, beat sheets
- **Tier 3a, drafts:** agents may write here
- **Tier 3b, accepted prose:** `books/*/raw/` — human promotion only

## Skill architecture

Skills are how Plotloom teaches any host agent the craft workflow
without locking you into one vendor. There are 18 of them
(SKL-001..018), grouped by pipeline stage:

- **Foundation:** story-ideation, character-engineering,
  worldbuilding, plot-architecture, genre-positioning-and-tropes
- **Drafting:** scene-writing, dialogue-subtext,
  emotional-storytelling, prose-composition
- **Memory:** continuity-management, epistemic-syuzhet-scheduler,
  series-recap-and-retcon
- **Judgment:** manuscript-evaluation, developmental-editing,
  line-editing, copyediting-and-proofreading,
  retention-and-hook-auditor, writers-room-ensemble

Each skill is a portable folder, not a prompt buried in code:

```text
.agents/skills/scene-writing/
  SKILL.md            frontmatter + when/inputs/procedure/outputs/gates
  scripts/            deterministic checker (PEP 723, exit 0/1/2/3)
  references/         conditional craft sheets, loaded only when needed
```

Five design rules keep the skill layer honest:

1. **Progressive disclosure.** The agent sees skill names and
   descriptions first, loads a body only when triggered, and loads
   reference sheets only when the scene demands them (dialogue
   sheet for dialogue-dominant scenes, emotion sheet for
   high-emotion scenes). At most 3 active skills per turn, at most
   2 conditional sheets, so context stays bounded.
2. **Negative triggers.** Every description ends with `Excludes:`
   naming what the skill must not be used for. Routing accuracy
   improves more from saying what a skill is not than from longer
   positive descriptions.
3. **Skills advise, code judges.** Each skill ships a checker script
   that delegates to the same validator the CLI uses. The skill
   gate and the CLI gate are literally the same code, so an agent
   cannot pass its own homework by a different standard.
4. **No recursion, no canon writes.** Skills never call other
   skills, and every skill body repeats the tier invariants: canon
   changes go through proposals with human approval.
5. **Trust-gated.** `plotloom trust` verifies frontmatter shape,
   scans for prompt-injection patterns, and hash-pins every
   SKILL.md so silent tampering is detected.

Subagents load only the skills their role needs. The scene-writer
gets scene-writing plus conditional dialogue/emotion sheets; the
continuity-auditor gets continuity-management and
manuscript-evaluation; the consolidator gets continuity-management
alone. Narrow skill sets are part of the isolation design, not an
oversight.


## Quick start

```sh
git clone <this-repo> plotloom && cd plotloom
uv venv .venv
uv pip install --python .venv/bin/python -e . pytest
.venv/bin/pytest -q            # 55 tests

# Create a novel workspace
.venv/bin/plotloom init ~/my-novel --title "My Novel"
.venv/bin/plotloom lint ~/my-novel
```

Then open `~/my-novel` in your agentic tool of choice. The workspace
ships with `AGENTS.md` (the rules), 18 portable skills in
`.agents/skills/`, 7 subagent definitions in `.claude/agents/`, and
the delegation protocol in `.harness/DELEGATION.md`. Ask the agent to
plan the premise, and it will follow the pipeline:
ideation → architecture → drafting → continuity → evaluation →
developmental → line editing → export.

### The per-scene loop, by hand

Everything the Chief Author does is also a CLI command, so you can
drive or inspect each step yourself:

```sh
cd ~/my-novel

# 1. Build a bounded packet for the writer (POV-filtered context)
plotloom packet . scene-writer \
  books/book-01/drafts/ch-01/sc-01-arrival.md \
  --spec books/book-01/planning/ch-01/sc-01-arrival.yaml

# 2. Hand the packet to a subagent; save its Markdown result, ingest it
plotloom ingest . scene-writer \
  books/book-01/drafts/ch-01/sc-01-arrival.md result.md

# 3. Critique with three isolated critics (packets, then ingest each)
plotloom packet . continuity-auditor books/book-01/drafts/ch-01/sc-01-arrival.md

# 4. Extract facts after the scene; stages a canon proposal
plotloom packet . consolidator books/book-01/raw/ch-01/sc-01-arrival.md
plotloom ingest . consolidator books/book-01/raw/ch-01/sc-01-arrival.md ops.json

# 5. You decide
plotloom review . list
plotloom review . approve prop-ledger-book-01-ch-01
plotloom review . approve prop-line-book-01-ch-01 --variant v1_tight
```

Useful inspection commands:

```sh
plotloom context . --pov char-elena --at book-01/ch-01   # what she knows
plotloom search . "harbor ledger" --until book-01/ch-05  # no future leaks
plotloom audit .        # continuity error density (CED)
plotloom dome .         # structural conflict rules
plotloom pipeline . status
plotloom export .       # Markdown + EPUB + DOCX + PDF
plotloom dashboard .    # static HTML status page
plotloom mcp .          # stdio MCP server for agent tools
```

### Headless mode (no host agent)

For CI or scripts, the same roles can call an OpenAI-compatible API
directly. This is a fallback, not the primary path:

```sh
export PLOTLOOM_LLM_BASE_URL=https://openrouter.ai/api/v1
export PLOTLOOM_LLM_API_KEY=...        # never commit this
export PLOTLOOM_LLM_MODEL=...
plotloom consolidate . books/book-01/raw/ch-01/sc-01-arrival.md
plotloom critique    . books/book-01/drafts/ch-01/sc-01-arrival.md
plotloom revise      . books/book-01/drafts/ch-01/sc-01-arrival.md
```

Without configuration these commands refuse to run rather than fake
a result. The writer still returns unconstrained prose; only the
extractor and critics use JSON.

## See it work

`examples/run_three_chapters.py` builds a complete 3-chapter,
1,640-word story ("The Harbor Ledger") from scratch and walks 26
gates: premise, character, world, plot, per-chapter POV context
(the chapter-3 secret is provably absent from chapter-1 context),
validators, human promotion, structural freeze, line editing, lint,
and future-leak search.

```sh
.venv/bin/python examples/run_three_chapters.py
```

The generated workspace, exports, and dashboard live in
`examples/three-chapter-run/`. A fresh scaffold is in
`examples/demo-workspace/`.

## Repository layout

```text
src/plotloom/
  agents.py       subagent roles, delegation packets, ingest gates
  scaffold.py     workspace template (tiers, skills, adapters)
  skills.py       18 portable skills + reference sheets + checkers
  validators.py   deterministic skill gates SKL-001..018
  epistemic.py    canon / belief / reveal queries over the ledger
  context.py      bounded POV context assembler (cache-stable prefix)
  consolidator.py fact extraction validation, bitemporal apply
  critic.py       isolated metadata-blinded critics
  revision.py     headless revision loop, max_revisions breaker
  editorial.py    freeze gate, churn ceiling, stet, anti-oscillation
  proposals.py    HITL queue: stage, approve, reject, apply variant
  indexer.py      disposable SQLite index, FTS5, staleness BFS
  retrieval.py    hybrid BM25 + TF-IDF search (RRF fusion)
  audit.py        CED auditor, DOME rules, telemetry, pre-tagger
  pipeline.py     Macro-SOP stages, gardener mode, escalation
  export.py       Markdown / EPUB / DOCX / PDF, stdlib only
  dashboard.py    static HTML status dashboard
  trust.py        skill trust gate: frontmatter, injection, hash pin
  forecast.py     100-endings premature-closure forecaster
  llm.py          OpenAI-compatible gateway (headless fallback)
  mcp_server.py   MCP stdio tools for agent hosts
  cli.py          command-line entry point
tests/            55 tests, including REV-01..10 alignment checks
docs/             ARCHITECTURE.md, IMPLEMENTATION_STATUS.md
prd-source/       the 9 PRD documents this implements
examples/         demo workspace + 3-chapter end-to-end run
```

Design rationale, invariants, and "where do I change X" guidance are
in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Honest scope

Plotloom implements a Phase 1 vertical slice of its PRD, hardened by
a research-alignment revision (REV-01..10). The deterministic core,
delegation loop, and gates are implemented and tested. Not yet
verified: a live model behind the headless fallback and a literary
50,000-word novel written end to end. A live subagent delegation
run (writer, revision gate, three parallel critics, staged
promotion) is recorded in `examples/live-delegation-run/`, and a
synthetic 50,586-word scale validation passes lint, index, search,
context, CED, DOME, and export in under a second total
(`examples/scale_validation.py`). Neural embeddings, a BookNLP
daemon, and trained reward models are represented by honest local
stand-ins (TF-IDF + hashing embeddings, regex pre-tagger with
coreference heuristic) and labelled as such.

The full done-vs-not-done map is in
[`docs/IMPLEMENTATION_STATUS.md`](docs/IMPLEMENTATION_STATUS.md).
Nothing in this README claims more than that document supports.
