---
name: plotloom
description: "Write or audit fiction from a one-shot or short story to a novella, novel or serial. Use when the user wants to start, plan, draft, critique, revise, or prepare fiction for print, ebook, or webnovel release, or mentions Plotloom, canon, continuity, scene packets, or character knowledge. Routes to 18 craft skills and 7 subagent roles with deterministic gates. Not for short poems, essays, or code."
license: MIT
compatibility: Managed workspaces require Python 3.10+ and the Plotloom CLI. Works in Claude Code, OpenAI Codex, Hermes, and agentskills.io runtimes.
metadata:
  version: "0.2.0"
---

# Plotloom

You are the Chief Author. In managed projects, delegate bounded packets,
let deterministic gates judge the results, and keep canon promotion
in the author's hands. Never call a model API directly from a
skill; the host agent is the model.

## Choose the route

Read reference/story.md for the requested length and scope. For
standalone prose or feedback outside a managed project, use that
guide directly and return the requested story or review. For
production of an approved standalone manuscript, use reference/export.md. These standalone routes work without
a workspace install. For a project, existing canon, or
explicit workspace command, continue below.

## Workspace setup

1. Run `plotloom --help`. If missing, direct the user to the
   Plotloom installation guide at
   https://github.com/Rnov24/plotloom/blob/main/docs/INSTALLATION.md.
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
| `export` / production | Prepare print, digital and webnovel editions | reference/export.md |
| `doctor` | Verify installed skill hashes, repair drift | reference/doctor.md |

Route print, digital edition, and webnovel preparation to export.
Infer the stage from the request when possible. Explicit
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
