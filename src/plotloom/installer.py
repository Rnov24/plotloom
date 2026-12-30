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
    "story": """# From the first paragraph to the last

Use this for planning, drafting or a full read. Follow the author's
form, length, voice and intended effect. Keep working notes private
unless requested. For a standalone prose request, draft and reread
the whole piece here. For managed projects use the workspace playbooks
and keep future events out of scene packets.

## Choose the scale

- One-shot or flash. Find the one experience worth staying for.
  Choose a situation that can carry the place, relationship and
  pressure together. Spend the available space on the change and its
  effect. A single paragraph can hold both. Cut introductions to
  side stories that would need another installment.
- Short story. Follow a question through a few consequential moments.
  A time jump can skip years if the reader can recognize what has
  endured and what has altered. Give a secondary character room to
  surprise the protagonist for reasons of their own.
- Novella. Let a first solution create a second problem. Follow its
  cost into a different part of life. Give a secondary thread space
  where it complicates the central choice or changes its meaning.
- Novel. Track what each important person pursues while offstage.
  At each arc boundary compare the opening expectations with the
  actual pages. Which promise has progressed, gone quiet, changed,
  or paid off? Where threads meet, show how one person's pursuit
  changes another's options. Give each returning POV a present
  purpose and a reminder rooted in what has changed since we left.
  In a series distinguish this volume's payoff from the longer arc.

Before drafting a pivotal moment, imagine two ways it could unfold
within the brief. Prefer the one most specific to these people and
this world. Check it against the desired tone. A plain admission may
cost a proud character more than any spectacular gesture.
Try changing who brings about the turn or when the reader learns why.
Check what an earlier detail means afterward. Let the reader weigh
conflicting motives where the narrator would leave them open.

## Read in order

1. First paragraph. What catches the ear or the imagination? Try
   entering through the narrator's judgment, a local custom, an
   ordinary task, or the premise itself. Choose the entry that makes
   the next sentence feel wanted. Let the opening pages establish
   who belongs here, how life works, and what might disturb it.
   A reader can wonder why something happens while understanding
   what they are watching. Give essential context directly when
   the narrator would. Leave room for curiosity.
2. Paragraphs. Follow the movement of attention within each one.
   What did its last sentence add, qualify, or leave ringing? Read
   that sentence beside the next paragraph's first. A reply,
   consequence, association or deliberate contrast can bridge them.
   If the cut confuses, restore the missing cue. When an object
   changes hands, check who last had it and how the next person
   gained access. A deliberate contradiction needs a reason for
   the reader to distrust the account. If the reader can
   already make the connection, try removing the explanation.
3. Middle. Identify what the reader expects now and where the story
   rewards or revises that expectation. Try swapping two stretches.
   If nothing changes, look for a repeated attempt with the same
   result. Let an earlier success, mistake or kindness alter the next
   attempt. Keep quiet passages that deepen pleasure, grief, intimacy
   or understanding. Summarize repetition and slow down where the
   pattern breaks.
4. Climax and aftermath. Trace the decisive act or recognition to
   evidence the reader saw earlier. Would it still happen if a stranger
   replaced this person or the setting changed? Strengthen the most
   relevant earlier choice or condition. Stay long enough to feel
   what changed for someone who has to live with it.
5. Last paragraph. Read it beside the first. What can the reader
   understand or feel now that was unavailable then? Check the main
   promise against that difference. An open ending can settle what
   a decision means while leaving its result uncertain. Read once
   without the last sentence. Keep it if it adds a turn, a precise
   feeling, or a cadence the piece needs. Avoid a compulsory moral,
   mirrored image or sequel tease.

For an audit, cite the earliest passage where the reading experience
breaks, name the consequence downstream and preserve a line that works.
Repair cause before rhythm. Reread the affected passage in context.
Judge only the span supplied and mark unseen payoffs as unverified.
""",
    "init": """# init

1. Run `plotloom install . --target <claude|codex|all>`.
2. Run `plotloom lint .` and report the result in one line.
3. Ask for the premise in the author's own words. Do not invent it.
4. Route to story-ideation (SKL-001).
""",
    "plan": """# plan

Use reference/story.md to choose the scale. A one-scene story can
hold multiple ordered beats. Label its initial beat in beat_type and
put its complete local change in outcome. Set story_end: true in the
last scene spec of a complete work, including a one-shot or a volume
that closes its own arc. Leave it unset on continuing installments.
For an ending, reader_effect.leaving can describe the final impression.

Start from the author's premise and existing plans. Work through
story-ideation, character-engineering, worldbuilding, and
plot-architecture in that order, with at most 3 active skills per
turn. Revisit the relevant stage when a later choice exposes a gap.
Run each stage's checker on the artifacts it produces.

Agree on the experience the book promises its readers. Capture it
as `reader_promise` in the positioning brief with author approval.
Use early scenes to test the promise in action. Keep a few explicit
voice choices and approved examples in the existing craft files.
Choose a detail of the opening world that gives the reader a sense
of the story ahead. Show a place, custom, or rule affecting someone
before it carries a major turn.

At a pivotal turn, use plot-architecture/references/narrative-choices.md
to compare agency and disclosure order within the author's constraints.
For a novel, group the beat sheet by arc, event and scene. Give each
event an initiating choice, resistance and a lasting consequence that
constrains a later event. Link these to graph node IDs. Compare event
time with disclosure order. Trace the climax back to the choices
that made its cost possible. For a one-shot, one event can suffice.

In planning, identify each participant's aim, mistaken assumption,
unspoken risk, first tactic and what could change it. Send only
observable behavior and POV knowledge. For example, the scene spec
can include the following optional fields.

```yaml
value_shift: {before: refusal, after: conditional access}
performance:
  - character: Pell
    tactic: Speak through the locked door.
    pressure: Elena starts reading the disputed sum aloud.
    response: Let her inside before the queue hears more.
context_query: harbor dues
context_tokens: 2400
```

For a scene where physical order matters, add a short physical_sequence.
Use consistent names for positions, custody and access. Each step gives
an on-page action, any conditions it requires and the state it changes.
Use preserves for state that must hold throughout a move, such as
a sealed envelope or an object that stays in someone's hands.
Entry comes from the actual preceding prose, or from the new place and
time after an intentional cut. Use only information safe for this POV.

```yaml
physical_sequence:
  entry: {door: locked, Elena: outside}
  steps:
    - action: Pell unlocks and opens the door.
      requires: {door: locked}
      sets: {door: open}
    - action: Elena steps inside and Pell shuts the door.
      requires: {door: open, Elena: outside}
      sets: {door: closed, Elena: inside}
  exit: {door: closed, Elena: inside}
```

Choose context_query for the prior exchange or object that matters.
Budget context_tokens for manuscript context after allowing room for
instructions, the scene spec and output. Check the exact earlier
passage when custody, wording or chronology matters. Keep obligation
IDs, payoff windows and secrets in planning. Put only the local
setup or authorized reveal in creative_direction.

Before locking the plan, use the opening-act reference in
plot-architecture to walk through the opening and the protagonist's
first consequential response. Check later turns where present.
Show whose routine the reader comes to care about, which world rule
affects their choices, what earlier action makes the turn possible,
and what its aftermath changes. Keep a baseline or attachment beat
before the inciting node unless the author records an `opening_waiver`.
Record the links in the plot graph and beat sheet. Track formal
promises in obligations.json and pass it to the plot checker with
`--obligations`. Use POV-safe scene specs to hand local beats to the
writer. Keep future payoffs in planning.

Submit canon changes through `.harness/proposals/` for author approval.
""",
    "write": """# write

You are the Chief Author. Use the creative selection reference in
scene-writing for pivotal scenes. Keep comparisons in the beat sheet
and send only the selected, POV-safe direction and immediate reader
effect in the scene spec. Routine scenes can start with the existing plan.

Use reference/story.md to check paragraph flow and the final page.
For each queued scene:
1. `plotloom packet . scene-writer <draft> --spec <spec>`
2. Give the packet to one writer, including `author_craft` and
   `drafting_steps`. Keep planning comparisons and checker instructions
   with the Chief Author. If the host has no delegation capability,
   write in the same bounded packet context. Return only Markdown prose.
3. Read the opening against the previous scene's ending and find where
   the planned outcome happens on the page. If the reply trails off
   before the turn or includes instructions or planning notes, request
   a complete prose delivery within the existing revision allowance.
   Then run `plotloom ingest . scene-writer <draft> <result.md>`.
   For a physical_sequence, pass the spec to the continuity auditor with
   `--spec <spec>`. Verify each required action in the actual prose using
   quotes in reading order. Check the final location, access and custody.
   A missing or reversed transition needs repair before promotion.
   The deterministic check validates the plan. The auditor checks the prose.
4. Validate `beat_type` and the opening contract per scene with
   scene-writing (`--spec <spec>`), plus dialogue-subtext and
   emotional-storytelling checkers as craft_flags demand.
5. Run retention-and-hook-auditor (`check_hooks.py --spec <spec>`) at
   every chapter boundary, not only when remembered.
6. Run the isolated critics before asking for promotion. For story_end, compare
   the first and last pages and the promised experience. Check the
   decisive moment, its cost, and what intentionally stays open.
   Otherwise at chapter boundaries, read the ending into the next opening when available.
   Confirm what the reader wants to follow and what they can reasonably
   infer. In the beat sheet, record the intended and observed reader
   effects with a short quote. Note the promise that remains open,
   changes, or pays off. If another chapter follows, use that entry
   to plan its opening. Keep undisclosed payoffs out of writer packets.
7. Record a verdict in the beat sheet after reviewing the evidence.
   PASS when the turn works and gates pass. PATCH a local defect.
   ROLLBACK when a revision damages a working passage, using the
   previous draft as the source for a focused repair. REWRITE when
   the staging cannot realize the approved turn. Preserve the scene
   contract and revision count. Escalate changes to the plan.
   PASS ends revision. For other verdicts set action in the problems
   brief. ROLLBACK also needs source_round matching the saved draft
   suffix. REWRITE omits current_draft. Ingest and check the result.
8. On a failed gate or a blocker/major critique, collect the smallest
   set of actionable issues. Include quoted strengths the fix should
   preserve. Pass `{"issues": [...], "strengths": [...]}` through
   `packet ... --problems <brief.json>` for focused revision.
   For an underlength draft, send the packet's measured word deficit
   and range. Expand the pressure, choice and consequence within the
   established scene. For a continuity error, quote the first break
   and follow the same person or object through the revision. Recheck
   the complete result for both length and continuity. If the first repair
   repeats the broken beat, use REWRITE with a compact beginning, middle and
   ending. Give each span a purpose and an approximate share of the target.
   Restate the exact point past which the object cannot change hands again.
   If the rest of the draft works, ask for a replacement passage instead.
   Give the passage's entry and exit states and a word allowance for the
   span. Replace one exact, unique anchor in a working copy. Reread both
   seams, then validate the complete scene before ingesting.
   Check that each repair replaces the affected beat instead of adding
   a second version after it. Before structural freeze, if a broken
   opening state or pervasive instruction echo makes the draft unusable,
   give the writer the same scene packet with `current_draft` omitted.
   Keep the brief and any passages to preserve. When the writer
   repeats the previous ending, invents a new conflict or stops at
   an intention, use a short REWRITE brief. State where everyone
   already is, the first new action, the pressure that changes the
   tactic, and the required final positions. Name any unsupported
   invention to remove. End the brief with the last observable action.
   Keep POV and voice constraints. Check the resulting passage against
   each required transition within the existing revision allowance.
   Escalate unresolved problems after the allowed revision rounds.
   If isolated critique is unavailable, run the same editorial
   checks as separate passes using their respective packets.
   Label them as self-review and show the author the evidence
   and proposed repair before promotion.
""",
    "critique": """# critique

Read the assembled manuscript once without planning notes. At each
arc boundary record what a first reader could recall, anticipate,
misunderstand or tire of, with passage references. Then compare with
the intended effects. Trace a failed payoff to its earliest missing
cue and check whether the ending delivers the promised experience.
Label this as simulated reader feedback. For a serial, also reread
each return after a gap for orientation and carried consequences.

For a full manuscript, use reference/story.md in reading order.
Review the middle and ending across scenes as Chief Author.
Use plot-architecture/references/narrative-choices.md to check for
repeated resolutions and reveals that leave earlier events unchanged. Check
each major obligation against actual passages of setup and payoff.
Pass --spec <spec> to plot, voice and continuity packets when available.
Use the final impression for a complete work.

Delegate plot-critic, continuity-auditor, and voice-critic in
parallel, isolated, metadata-blinded packets. Ingest each result
with `plotloom ingest`. Critics check missing grounding/attachment
before conflict as a Major issue (unless covered by an explicit author
`opening_waiver`, never agent convenience). Critics report issues with
verbatim evidence—or, for missing grounding only, absence evidence
naming the position (e.g., no ordinary-life scene before word N)—and
root_cause_id; they never edit prose and never score.

For an opening act, read from the first page through the first
consequential response using the opening-act reference in
plot-architecture. Identify the earliest missing link and what it
leaves the reader unable to understand or care about.

Read the plot and voice reports for what worked, what weakened the
reader's experience, and the earliest repair that would matter.
Check that each quote belongs to the draft under review before using it.
Preserve a quoted strength with its effect in the revision brief.
Use the plot critic for character agency, escalation, setup, and the
reader's next question or final impression. Use the voice critic for specificity, subtext,
rhythm, and productive ambiguity. Keep continuity review independent.
Treat a critic's reader response as a hypothesis grounded in the prose.
At author review, compare it with the observed response. Carry forward
only author-confirmed preferences in the craft files.
""",
    "consolidate": """# consolidate

After a scene is promoted to books/*/raw/, delegate the
consolidator packet. It proposes ADD/UPDATE/DELETE/NOOP fact
operations citing raw/ or locked/ only. Stage proposals; canon
changes only on author approval via `plotloom review`.

At chapter close run `plotloom chapter-state . book-01/ch-01` with the
current coordinate. Keep the report with the editor. Its planning_only
section includes future promises. Reconcile accepted scenes in order. Replace the
chapter entry in the planning beat sheet by coordinate on each pass.
Record completed events, changes to relationships, locations, beliefs
and object holders, with before, after and source passage for each.
List newly opened and resolved obligations by ID. Compare with the
last approved state and pending proposals before staging differences.
Use accepted for an active promise, bound for a scheduled one, retired
after evidenced fulfillment, and target_payoff_window for timing.
Keep future plans separate from established events. Verify the next
opening against the final action and recheck dependent entries after
a revision.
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
    "export": """# Production and export

Use this when the author asks to prepare a paperback, hardcover, ebook,
digital reading copy, or webnovel release. Start from the approved
manuscript and the intended reader's format. When a printer, retailer,
or serial platform is named, check its current official specifications.
If the destination is undecided, produce a review copy and record which
specifications need confirmation.

## Prepare the edition

1. Identify the book, approved revision, edition, language, author
   credit, and destination. Check volume and chapter order, title
   consistency, scene breaks, and the inclusion of approved front and
   back matter. Use the author's approved metadata, synopsis, credits,
   and artwork. Confirm permissions, edition identifiers and disclosures
   where the destination requires them.
2. In a managed project, use `books/<book>/raw/` as the manuscript
   source. Run `plotloom export . --book book-01` for Markdown, DOCX,
   EPUB and PDF reading copies under the book's `outputs/` directory.
   Use DOCX or Markdown as a handoff to layout or ebook tooling. For a
   standalone story, use the author's approved text directly.
3. Proof the actual generated files in reading order. Compare chapter
   openings, scene breaks, italics, special characters and the final
   paragraph against the manuscript. Record the source revision,
   format, checks completed and any defects in the handoff. Route text
   corrections through the author and regenerate affected editions.

## Print edition (hard copy)

- Confirm trim size, binding, bleed, paper and gutter with the printer.
  Typeset the interior for those specs. Decide chapter starts, folios,
  running heads, and the treatment of blanks and scene breaks. Check
  margins, widows and orphans, glyphs, and image quality.
- Lock the interior page count before building the full cover from the
  printer's template. Check front, spine, back, bleed, safe areas and
  barcode placement if applicable. Paperback and hardcover templates
  can differ even at the same trim.
- Deliver the interior PDF and cover files the printer requests.
  Preflight against its PDF standard and font and color requirements.
  Inspect a physical proof before approving the print run. Plotloom's
  built-in PDF is a basic reading proof with limited character support.

## Digital edition (soft copy)

- Use DOCX for an editable handoff, PDF for a fixed-page review, and
  reflowable EPUB for ordinary prose ebooks. For release EPUB, use
  ebook tooling to check or add title, creator, language, identifier,
  cover, chapter navigation, semantic headings and accessibility
  details such as alt text where applicable.
- Run EPUBCheck for EPUB and open the result on representative readers.
  Check the table of contents, font resizing, dark mode, scene breaks,
  chapter links and cover. Check the retailer preview when available.
  Attach the actual validation result if claiming the file passed.

## Webnovel

- Run `plotloom export . --book book-01 --format webnovel` for
  `outputs/webnovel.zip`. It holds UTF-8 Markdown chapter bodies
  with scene separators and a manifest mapping upload order to source
  chapters. Treat one source chapter as one upload by default. If
  platform limits require a split, choose a natural turn and check
  the new ending against the next opening.
- Prepare the series title, synopsis, cover, tags, warnings and any
  author notes separately from the prose. Set the release order,
  time zone, cadence and buffer from the chapters actually ready.
- Preview a short and a long chapter on mobile. Check pasted formatting,
  scene breaks, navigation, and whether each installment earns its
  ending. A finale can deliver closure while leaving a larger arc open.
  Hand over the pack and release notes for author approval before any
  upload or scheduling.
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
description: "Write or audit fiction from a one-shot or short story to a novella, novel or serial. Use when the user wants to start, plan, draft, critique, revise, or prepare fiction for print, ebook, or webnovel release, or mentions Plotloom, canon, continuity, scene packets, or character knowledge. Routes to 18 craft skills and 7 subagent roles with deterministic gates. Not for short poems, essays, or code."
license: MIT
compatibility: Managed workspaces require Python 3.10+ and the Plotloom CLI. Works in Claude Code, OpenAI Codex, Hermes, and agentskills.io runtimes.
metadata:
  version: "{VERSION}"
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
"""

OPENAI_YAML = """interface:
  display_name: "Plotloom"
  short_description: "Draft and review fiction from one-shots to long novels"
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
