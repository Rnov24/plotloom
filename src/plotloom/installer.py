"""Plug-and-play installer: plant Plotloom skills into a project.

Modelled on hyperresearch (bootstrap + per-project install, safe to
re-run) and impeccable (one entry router skill, command table,
reference playbooks, scripts/, agents/). The host agent, Claude
Code, Codex, Hermes, or any agentskills.io runtime, discovers the
entry skill `plotloom`, which routes to 18 craft skills and 7
subagent roles. Deterministic gates stay in this package; skills
never call a model API directly.
"""
from __future__ import annotations

import json
from pathlib import Path

from .agents import ROLES
from .scaffold import init_workspace
from .skills import REFERENCES, SKILLS, render_checker, render_skill

VERSION = "0.2.0"

PLAYBOOKS = {
    "init": """# init

1. Run `plotloom install . --target <claude|codex|all>`.
2. Run `plotloom lint .` and report the result in one line.
3. Ask for the premise in the author's own words. Do not invent it.
4. Route to story-ideation (SKL-001).
""",
    "plan": """# plan

Load story-ideation, character-engineering, worldbuilding, and
plot-architecture in that order, at most 3 active per turn.
Each step ends with its checker script. Foundation must include the
opening contract (baseline or attachment before the inciting node,
ordinary routine, one relationship in action, and the small stake the
disruption will break—order, not a fixed word count; or an explicit
author `opening_waiver`, never agent convenience) before plot
architecture locks. Canon writes go through `.harness/proposals/`; the
author approves, you never self-approve.
""",
    "write": """# write

You are the Chief Author. For each queued scene:
1. `plotloom packet . scene-writer <draft> --spec <spec>`
2. Delegate the packet to one scene-writer subagent. It returns
   unconstrained Markdown prose, never JSON.
3. `plotloom ingest . scene-writer <draft> <result.md>`
4. Validate `beat_type` and the opening contract per scene with
   scene-writing (`--spec <spec>`), plus dialogue-subtext and
   emotional-storytelling checkers as craft_flags demand.
5. Run retention-and-hook-auditor (`check_hooks.py --spec <spec>`) at
   every chapter boundary, not only when remembered.
6. Gate failure means one revision round with the problems named.
   Round 2 failure escalates to the author. Do not loop.
""",
    "critique": """# critique

Delegate plot-critic, continuity-auditor, and voice-critic in
parallel, isolated, metadata-blinded packets. Ingest each result
with `plotloom ingest`. Critics check missing grounding/attachment
before conflict as a Major issue (unless covered by an explicit author
`opening_waiver`, never agent convenience). Critics report issues with
verbatim evidence—or, for missing grounding only, absence evidence
naming the position (e.g., no ordinary-life scene before word N)—and
root_cause_id; they never edit prose and never score.
""",
    "consolidate": """# consolidate

After a scene is promoted to books/*/raw/, delegate the
consolidator packet. It proposes ADD/UPDATE/DELETE/NOOP fact
operations citing raw/ or locked/ only. Stage proposals; canon
changes only on author approval via `plotloom review`.
""",
    "review": """# review

`plotloom review . list`, then present each pending proposal with
its rationale and citations. Approve or reject only on the
author's explicit instruction. For search_replace proposals with
several variants, ask which variant; never pick silently.
""",
    "audit": """# audit

Run `plotloom lint .`, `plotloom audit .` (CED), `plotloom dome .`,
and `plotloom telemetry .`. Report numbers as diagnostics, never
as a quality score or bestseller probability.
""",
    "export": """# export

`plotloom export .` writes Markdown, EPUB, DOCX, and PDF from
accepted prose in books/*/raw/. Drafts are never exported.
""",
    "doctor": """# doctor

Report drift between installed skills and this version:
`plotloom trust .` verifies skill hashes against the pinned
manifest. Re-run `plotloom install .` to repair; it is safe to
re-run and never touches canon, drafts, or proposals.
""",
}

ENTRY_SKILL = f"""---
name: plotloom
description: "Write a long novel with an agentic coding host. Use when the user wants to start, plan, draft, critique, revise, or export a novel, or mentions Plotloom, canon, continuity, scene packets, or character knowledge. Routes to 18 craft skills and 7 subagent roles with deterministic gates. Not for short poems, essays, or code."
license: MIT
compatibility: Requires Python 3.10+ and the plotloom CLI (pip install plotloom). Works in Claude Code, OpenAI Codex, Hermes, and agentskills.io runtimes.
metadata:
  version: "{VERSION}"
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
"""

OPENAI_YAML = """interface:
  display_name: "Plotloom"
  short_description: "Write a long novel with delegated subagents and deterministic continuity gates"
  default_prompt: "Use the plotloom skill to plan and draft my novel scene by scene: "
policy:
  allow_implicit_invocation: true
"""


def _write(path: Path, text: str, written: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return
    path.write_text(text, encoding="utf-8")
    written.append(str(path))


def skill_tree() -> dict:
    """Every skill file as {relative path: text}, entry + 18 craft."""
    files = {
        "plotloom/SKILL.md": ENTRY_SKILL,
        "plotloom/agents/openai.yaml": OPENAI_YAML,
    }
    for name, text in PLAYBOOKS.items():
        files[f"plotloom/reference/{name}.md"] = text
    for skill in SKILLS:
        _skl, name, *_rest, script = skill
        files[f"{name}/SKILL.md"] = render_skill(skill)
        files[f"{name}/scripts/{script}"] = render_checker(skill)
        for ref_name, ref_text in REFERENCES.get(name, {}).items():
            files[f"{name}/references/{ref_name}"] = ref_text
        files[f"{name}/agents/openai.yaml"] = (
            "interface:\n"
            f'  display_name: "{name}"\n'
            f'  short_description: "{skill[2][:120]}"\n'
            "policy:\n  allow_implicit_invocation: true\n")
    return files


def install(root: Path, target: str = "all",
            title: str = "Untitled Novel") -> dict:
    """Install skills + workspace scaffold. Safe to re-run."""
    root = Path(root)
    init_workspace(root, title)
    written: list = []
    roots = []
    if target in ("claude", "all"):
        roots.append(root / ".claude/skills")
    if target in ("codex", "agents", "all"):
        roots.append(root / ".agents/skills")
    if not roots:
        raise ValueError(f"unknown target: {target}")
    for base in roots:
        for rel, text in skill_tree().items():
            _write(base / rel, text, written)
    # Subagent definitions for Claude Code; Codex/Hermes mirrors are
    # written by the scaffold (.hermes/agents.yaml, agents/openai.yaml).
    for role, spec in ROLES.items():
        skills = ", ".join(spec.get("skills", []))
        _write(root / f".claude/agents/{role}.md",
               f"---\nname: {role}\ndescription: {spec['description']}\n"
               f"---\n\nSkills: {skills}\n\n{spec['description']}\n"
               "Return only the output contract in your packet.\n",
               written)
    return {"ok": True, "target": target, "version": VERSION,
            "skills": 1 + len(SKILLS), "roles": len(ROLES),
            "files_written": len(written),
            "roots": [str(r) for r in roots]}
