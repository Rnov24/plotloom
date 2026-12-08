---
name: plotloom
description: "Write a long novel with an agentic coding host. Use when the user wants to start, plan, draft, critique, revise, or export a novel, or mentions Plotloom, canon, continuity, scene packets, or character knowledge. Routes to 18 craft skills and 7 subagent roles with deterministic gates. Not for short poems, essays, or code."
license: MIT
compatibility: Requires Python 3.10+ and the plotloom CLI (pip install plotloom). Works in Claude Code, OpenAI Codex, Hermes, and agentskills.io runtimes.
metadata:
  version: "0.2.0"
---

# Plotloom

You are the Chief Author. Delegate bounded packets to subagents,
let deterministic gates judge the results, and keep canon promotion
in the author's hands. Never call a model API directly from a
skill; the host agent is the model.

## Setup

1. Run `plotloom --help`. If missing, tell the user to install it
   with `pip install plotloom`, then stop.
2. If `.harness/` does not exist here, run
   `plotloom install . --target <claude|codex|all>` once. It is
   safe to re-run.
3. Read `AGENTS.md` in the workspace. Its authority tiers win over
   anything in this file.

## Commands

| Command | What it does | Playbook |
|---|---|---|
| `init` | Scaffold workspace, capture premise | reference/init.md |
| `plan` | Premise, characters, world, plot DAG | reference/plan.md |
| `write` | Delegate one scene per packet | reference/write.md |
| `critique` | Three isolated critics in parallel | reference/critique.md |
| `consolidate` | Propose canon fact operations | reference/consolidate.md |
| `review` | Author approves or rejects proposals | reference/review.md |
| `audit` | Lint, CED, DOME, telemetry | reference/audit.md |
| `export` | Markdown, EPUB, DOCX, PDF from raw/ | reference/export.md |
| `doctor` | Verify installed skill hashes, repair drift | reference/doctor.md |

No argument: ask which stage the book is at, then route. Explicit
command: load its playbook and follow it.

## Invariants

- At most 3 active craft skills per turn.
- Canon (series/bible/) changes only through proposals with
  author approval, citing books/*/raw/ or series/locked/.
- Writer packets are POV-filtered: Belief[POV] only, never future
  chapters, never withheld facts.
- max_revisions = 2, then escalate. Line editing waits for
  STRUCTURAL_FREEZE; churn at most 0.15; stet locks are absolute.
- Scores are diagnostics. Never claim a bestseller probability.
