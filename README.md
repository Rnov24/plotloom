# Plotloom

A plug-and-play skill pack for writing long novels inside an
agentic coding host: Claude Code, Codex, Hermes, or any
agentskills.io runtime.

Long novels break LLM writers three ways. They forget canon, they
leak secrets a POV character cannot know yet, and their voice
drifts under revision. Plotloom fixes the structure around the
model instead of asking for a bigger prompt: bounded delegation
packets, POV-filtered context, isolated critics, deterministic
gates, and canon that only changes with the author's approval.

The host agent is the model. Skills never call a model API.

## Install

```bash
pip install plotloom        # or, from this repo: pip install -e .
cd my-novel
plotloom install . --target claude   # or codex, or all
```

Safe to re-run; re-installing repairs skill drift and never touches
canon, drafts, or proposals. Restart the agent session, then invoke
the `plotloom` skill.

That plants into your project:

```text
.claude/skills/  or  .agents/skills/
  plotloom/            entry router: SKILL.md, reference/ playbooks,
                       agents/openai.yaml
  story-ideation/      18 craft skills, each with SKILL.md,
  character-engineering/  references/ sheet, scripts/ checker,
  scene-writing/       agents/openai.yaml
  ...
.claude/agents/        7 subagent roles (scene-writer, critics,
                       consolidator, editors)
AGENTS.md              authority tiers and working rules
series/bible/          canon, changed only via proposals
books/book-01/         planning/, drafts/, raw/ (accepted prose)
.harness/              proposal queue, scene queue, decision log
```

## How it works

You are talking to the Chief Author. It delegates, gates judge,
you approve.

| Command | What happens |
|---|---|
| `init` | Scaffold workspace, capture the premise |
| `plan` | Premise, characters, world, plot DAG, each checker-gated |
| `write` | One scene-writer subagent per bounded POV packet |
| `critique` | Plot, continuity, voice critics in parallel, blinded |
| `consolidate` | Fact operations proposed from accepted prose |
| `review` | You approve or reject every canon change |
| `audit` | Lint, CED, DOME, telemetry as diagnostics |
| `export` | Markdown, EPUB, DOCX, PDF from accepted prose |
| `doctor` | Verify installed skill hashes, repair drift |

Under the skills sits a small deterministic CLI. The gates are the
same code whether a skill checker or the CLI runs them:

```bash
plotloom packet . scene-writer books/book-01/drafts/ch-04/sc-01.md \
  --spec books/book-01/planning/ch-04/sc-01.yaml
plotloom ingest . scene-writer books/book-01/drafts/ch-04/sc-01.md result.md
plotloom lint . && plotloom audit . && plotloom export .
plotloom review . list
```

## Invariants

At most 3 active craft skills per turn. Canon changes only through
proposals citing accepted prose, approved by the author. The writer
sees only what its POV character believes, never future chapters or
withheld facts. Two revision rounds maximum, then it escalates to
you. Line editing waits for structural freeze, churn capped at
0.15, stet locks absolute. Scores are diagnostics; Plotloom never
claims a bestseller probability.

## Proof

- `examples/three-chapter-run/`: The Harbor Ledger, 3 chapters,
  1,640 words, 26 gates, secret withheld from POV context until
  its reveal chapter.
- `examples/live-delegation-run/`: real subagents wrote chapter 4;
  the gate rejected an over-length draft, the revision passed,
  three critics ran in parallel, promotion awaits author approval.
- `examples/scale_validation.py`: synthetic 50,586 words through
  lint, index, search, context, CED, DOME, export in under a second.

49 tests: `pytest -q`.

## Scope

Skill pack plus CLI gates. No web studio, no server, no accounts,
no direct-API model calls. Embeddings and entity tagging are
labelled local stand-ins (hashing embeddings, regex pre-tagger)
until a host provides better. Trimmed PRD: `docs/PRD.md`.
Architecture: `docs/ARCHITECTURE.md`. Honest status:
`docs/IMPLEMENTATION_STATUS.md`.

## Layout

```text
skills/          committed skill tree (entry router + 18 craft)
src/plotloom/    deterministic engine: gates, packets, ingest,
                 epistemic memory, installer, MCP server
scripts/         build_skills.py regenerates skills/ from source
examples/        proof runs
docs/            PRD, architecture, status
prd-source/      original Novel-Harness PRD, research history
```
