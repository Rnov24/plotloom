"""SKL-001..SKL-012 portable skill definitions (PRD SKL-004).

Each skill renders to .agents/skills/<name>/SKILL.md with the 6-field
agentskills.io frontmatter, plus a deterministic PEP 723 checker in
scripts/. Bodies stay well under the 500-line cap.
"""
from __future__ import annotations

import json

# id, name, description, trigger, inputs, procedure, outputs, gates, script
SKILLS = [
    ("SKL-001", "story-ideation",
     "Turn a rough novel idea into a validated premise contract. Use at project start or when the premise changes.",
     "New project, or premise-contract.json missing/invalid.",
     ["author idea (any form)", "craft/positioning-brief.json if present"],
     ["Interview for protagonist, wound, and central conflict; do not invent silently.",
      "Draft 2-3 causally grounded premise forks; let the author pick (HITL Tier 1).",
      "Write books/book-01/planning/premise-contract.json.",
      "Run scripts/validate_premise.py; fix until it passes."],
     ["planning/premise-contract.json"],
     ["Schema-valid premise contract", "No bestseller-probability claims (R17)"],
     "validate_premise.py"),
    ("SKL-002", "character-engineering",
     "Build character sheets with psych engine, voice anchors, and epistemic ledger. Use after premise validation.",
     "Premise validated, or plot flags missing motivation.",
     ["premise-contract.json", "series/bible/characters/ (existing cast)"],
     ["For each major character: wound, lie, want, need, arc type.",
      "Also define ordinary life, everyday competence, and one relationship shown in action before crisis.",
      "Add HEXACO distribution, CAPS if-then rules, voice register, prohibitions.",
      "Seed epistemic_ledger with what they know at story start (and what they falsely believe).",
      "Write series/bible/characters/char-<slug>.md via a proposal if status is canon.",
      "Run scripts/validate_character_ledger.py."],
     ["series/bible/characters/char-*.md"],
     ["psych_engine complete",
      "Major characters have ordinary life, everyday competence, and one pre-crisis relationship in action",
      "Every canon assertion cites raw/ or locked/"],
     "validate_character_ledger.py"),
    ("SKL-003", "worldbuilding",
     "Define world invariants, places, rules with costs and failure modes. Use post-premise or just-in-time for a scene entity.",
     "Post-ideation setup, or a scene needs a new entity.",
     ["premise-contract.json", "series/locked/world-invariants.json"],
     ["State each rule with its cost and failure mode (Sanderson).",
      "Keep world-invariants.json under the 1,500-token always-active budget.",
      "Key places get a lived routine as well as sensory anchors and travel-time constraints.",
      "Run scripts/check_world_budget.py."],
     ["series/locked/world-invariants.json (proposal)", "series/bible/places/loc-*.md"],
     ["Invariants within token budget", "No rule without a cost"],
     "check_world_budget.py"),
    ("SKL-004", "plot-architecture",
     "Build the fabula DAG, syuzhet order, beat sheet, and obligations. Use after ideation, character, and world basics.",
     "SKL-001..003 validated (relaxed for purely introspective works).",
     ["premise-contract.json", "character sheets", "world invariants"],
     ["Lay out event nodes with kind (baseline, attachment, inciting, escalation, aftermath, climax, resolution, other), fabula_time, syuzhet_order, causal_parents.",
      "Opening contract: place a baseline or attachment node before the first inciting node in syuzhet order, showing the protagonist in an ordinary routine, one relationship in action, and the small stake the disruption will break. An inciting, escalation, or climax node may not be first without an author-approved opening_waiver (approved_by, reason) recorded in plot-graph.json—a waiver is the author's explicit choice, never the agent's convenience. The contract is order, not a fixed word count (a slow burn may spend a whole first chapter on baseline; a thriller may ground in 300 words).",
      "Check the DAG is acyclic and every node is reachable from a root node.",
      "Register Chekhov obligations; at most 4 active subplots per arc.",
      "Run scripts/validate_plot_dag.py."],
     ["planning/plot-graph.json", "planning/beat-sheet.json", "series/bible/threads/obligations.json"],
     ["Acyclic causal DAG",
      "Opening contract satisfied (baseline/attachment before inciting, or explicit author opening_waiver)",
      "Obligations capped and scheduled"],
     "validate_plot_dag.py"),
    ("SKL-005", "scene-writing",
     "Draft one scene in a single unified pass from its scene spec and bounded POV context. Use per queued scene.",
     "Scene spec queued in .harness/scene_queue.json.",
     ["scene-spec YAML", "assembled Tier 0 context (plotloom context)"],
     ["Hydrate context; load at most 2 conditional reference sheets (<=1,500 tokens).",
      "Draft complete prose in one pass: hook/orient/connect under 150 words, time/space anchor in first 2 sentences, no exposition block over 120 words. Opening exception: the first scene of a book or new arc grounds the reader in ordinary life and relationship before the major problem lands (order, not a fixed word count—a slow burn may spend a whole first chapter on baseline; a thriller may ground in 300 words). A baseline or attachment scene changes what the reader knows and cares about, which counts as change.",
      "Never reveal a withheld_fact_id or anything outside Belief[POV].",
      "Write drafts/ch-XX/sc-YY-<slug>.md; append the scene delta to the scratchpad.",
      "Run scripts/check_scene_card_compliance.py with --spec <spec>."],
     ["books/*/drafts/ch-*/sc-*.md", "scene delta (scratchpad)"],
     ["beat_type compliance (ch-01/sc-01 may not be inciting/escalation/climax without explicit author opening_waiver)",
      "Word count within +/-15% of target", "Zero withheld-fact leaks", "Single writer only"],
     "check_scene_card_compliance.py"),
    ("SKL-006", "dialogue-subtext",
     "Audit or support dialogue so lines carry subtext and physical beats. Use when craft_flags.dialogue_dominant or in audit mode.",
     "dialogue_dominant scene, or standalone dialogue audit.",
     ["draft scene", "character voice registers"],
     ["Each exchange must change information, power, or relationship; low-stakes exchanges that build attachment or reveal routine are exempt from change-or-cut.",
      "Anchor lines in physical beats; cut on-the-nose exposition.",
      "Check each speaker against voice_register and prohibitions."],
     ["dialogue audit notes / conditional reference sheet"],
     ["No standalone dialogue rewrite detached from beats"],
     "check_dialogue.py"),
    ("SKL-007", "emotional-storytelling",
     "Shape emotional beats with sensory grounding and appraisal vectors. Use when craft_flags.high_emotion or a climax reads flat.",
     "high_emotion scene, or flat-climax audit.",
     ["scene spec appraisal vector", "character psych engine"],
     ["Name the appraisal (goal relevance, congruence, agency, coping, norm fit).",
      "Ground emotion in specific sensory detail, not emotion labels.",
      "Vary intensity across the full range, including low intensity; warm or neutral ordinary beats are allowed and required for contrast."],
     ["emotion audit notes / conditional reference sheet"],
     ["No plot-structure changes from this skill"],
     "check_emotion.py"),
    ("SKL-008", "prose-composition",
     "One polish pass on a fresh scene draft for rhythm and clarity without changing outcomes. Use right after scene-writing, round 0 only.",
     "Completed SKL-005 draft, revision_round == 0.",
     ["draft scene", "craft/style-sheet.md", "voice profile"],
     ["Tighten rhythm, cut filler, keep dialect and free indirect discourse intact.",
      "Do not add characters or change plot outcomes.",
      "One pass only; further changes go through editorial skills."],
     ["polished draft scene"],
     ["Exactly one pass", "Voice preserved"],
     "check_prose.py"),
    ("SKL-009", "continuity-management",
     "Hydrate pre-write context and consolidate post-write canon deltas into proposals. Use before and after every scene.",
     "Pre-write hydration, post-write consolidation, or retcon event.",
     ["state-ledger.json", "bible artifacts", "scene delta"],
     ["Pre-write: assemble Canon/Belief/Syuzhet slice for the POV at T_scene.",
      "Post-write: extract ADD/UPDATE/DELETE/NOOP fact operations with citations.",
      "Stage .harness/proposals/ for HITL; never mutate canon directly.",
      "Focalized lies are not canon bugs; flag only true contradictions."],
     ["context pack", ".harness/proposals/prop-*.json"],
     ["Drafting agent has no canon write path", "Every proposal cites raw/ or locked/"],
     "check_continuity.py"),
    ("SKL-010", "manuscript-evaluation",
     "Evaluate a draft arc with deterministic gates plus isolated, metadata-blinded critics. Use at chapter/arc boundaries.",
     "Chapter or arc draft complete.",
     ["drafts/ or raw/ prose", "obligations", "state ledger"],
     ["Run Layer 1 gates first (schema, wiki-lint, P90 pattern linter).",
      "Run isolated critics (plot, continuity, voice) blinded to author/date metadata; critics must check grounding and attachment before conflict (missing grounding is a Major issue unless waived by the author).",
      "Emit typed EditorialIssue objects linked by root_cause_id; absence evidence naming the position (e.g., no ordinary-life scene before word N) is valid for missing grounding as the one exception to verbatim-quote evidence.",
      "Scores are diagnostic only; never a bestseller probability."],
     [".harness/editorial_issues.jsonl"],
     ["Zero-diff: evaluation never edits prose", "max_revisions = 2 circuit breaker"],
     "check_evaluation.py"),
    ("SKL-011", "developmental-editing",
     "Macro structural revision via AST ops on an isolated branch, ending in STRUCTURAL_FREEZE sign-off.",
     "Editorial roadmap flags P1 macro issues, or line editing escalates.",
     ["editorial issues", "plot graph", "drafts"],
     ["Work on branch pass/01-dev; propose MOVE/MERGE/DELETE/SPLIT ops.",
      "Archive cuts in .harness/cuts_archive.md; honor locked beats.",
      "Re-sync continuity; blind A/B pre vs post (advisory in literary mode).",
      "On HITL approval emit structural-signoff.json with scene hashes."],
     ["revision proposals", "planning/structural-signoff.json"],
     ["No sentence-level polish here", "Freeze is one-way"],
     "check_developmental.py"),
    ("SKL-012", "line-editing",
     "Voice-preserving minimal-diff line edits after STRUCTURAL_FREEZE. Blocked until structure_locked is true.",
     "structural-signoff.json exists with structure_locked: true.",
     ["frozen drafts", "style sheet", "stet locks"],
     ["Paragraph-scoped SEARCH/REPLACE, 2-3 variants, minimal churn.",
      "Respect stet_lock spans absolutely; churn ratio must stay <= 0.15.",
      "Log every decision in decision_log.jsonl (anti-oscillation)."],
     ["line-edit proposals"],
     ["Blocked when structure not locked", "Churn <= 0.15", "Zero stet violations"],
     "check_line_edit.py"),
]

SKILLS += [
    ("SKL-013", "genre-positioning-and-tropes",
     "Position the book against genre contracts and trope expectations. Use after ideation, before drafting.",
     "Premise complete; positioning brief missing or stale.",
     ["premise-contract.json", "craft/positioning-brief.json"],
     ["Name the persona cluster (commercial or literary) honestly.",
      "List BISAC categories and comp titles that actually comp.",
      "State which tropes are honored, subverted, or refused.",
      "Run scripts/check_positioning.py."],
     ["craft/positioning-brief.json"],
     ["No bestseller probability claims", "Comps must be real books"],
     "check_positioning.py"),
    ("SKL-014", "epistemic-syuzhet-scheduler",
     "Schedule reader reveals against character knowledge for dramatic irony. Use after plot architecture.",
     "Plot graph validated; reveals unscheduled.",
     ["plot-graph.json", "state-ledger.json"],
     ["Order reveals so the reader learns key facts before or after the POV on purpose, never by accident.",
      "Check no reveal precedes the fact being true.",
      "Run scripts/check_syuzhet.py."],
     ["state-ledger.json reveals (proposal)"],
     ["Reveal order is intentional and documented"],
     "check_syuzhet.py"),
    ("SKL-015", "copyediting-and-proofreading",
     "Mechanical correctness pass after line editing sign-off. Use last, before export.",
     "Line editing converged and approved.",
     ["frozen prose", "craft/style-sheet.md"],
     ["Fix spelling, punctuation, consistency of names and numbers.",
      "Never change voice, dialect, or structure here.",
      "Run scripts/check_copyedit.py."],
     ["copyedit proposals"],
     ["No structural or voice changes"],
     "check_copyedit.py"),
    ("SKL-016", "retention-and-hook-auditor",
     "Audit chapter endings and openings for reader retention hooks. Use at chapter boundaries.",
     "Chapter draft complete.",
     ["chapter prose"],
     ["Check the opening re-anchors time, place, and POV quickly; at book or arc starts, openings ground the reader in ordinary life and relationship before they hook with the major problem (order, not a fixed word count).",
      "Check opening-chapter reveal budget: at most one major revelation per opening chapter until attachment is established.",
      "Check recovery pacing: after a crisis chapter, the next chapter carries an aftermath or attachment beat before new major escalation, unless explicitly waived by the author (never agent convenience).",
      "Check the final paragraph opens a question, threat, or promise (required when craft_flags.serial is true).",
      "Run scripts/check_hooks.py with --spec <spec>."],
     ["hook audit notes"],
     ["Opening contract enforced at book/ch-01 starts (baseline/attachment before inciting/escalation/climax, or explicit author opening_waiver)",
      "Serial endings require a hook signal when craft_flags.serial is true",
      "No retention guarantees beyond structural gates"],
     "check_hooks.py"),
    ("SKL-017", "writers-room-ensemble",
     "Simulate character proposals in isolation, then let the single writer draft. Use for complex ensemble scenes.",
     "Scene flagged complexity: ensemble.",
     ["character sheets", "scene spec"],
     ["Each character specialist proposes actions in isolation.",
      "Chief author picks; the single writer drafts unified prose.",
      "Never let ensemble workers write prose directly.",
      "Run scripts/check_ensemble.py."],
     ["ensemble-proposals.json"],
     ["Single-writer rule holds", "Simulation caps respected"],
     "check_ensemble.py"),
    ("SKL-018", "series-recap-and-retcon",
     "Spoiler-free recaps and non-destructive retcons across books. Use at book boundaries or on retcon.",
     "New book starting, or canon must change.",
     ["state-ledger.json", "dependency edges"],
     ["Recap only facts revealed to the reader so far.",
      "For a retcon, compute the dependency blast radius first.",
      "Stage everything as proposals for human approval.",
      "Run scripts/check_retcon.py."],
     ["recap.md", "retcon proposals"],
     ["No spoilers in recap", "Blast radius reported before approval"],
     "check_retcon.py"),
]

REFERENCES = {
    "dialogue-subtext": {"dialogue-subtext.md": """# Dialogue subtext sheet
Stylized fluency: polished lines are fine when the character would
perform; gated non-fluency (hesitation, repair, trailing off) marks
pressure, not realism for its own sake. CAT accommodation: speakers
converge toward or diverge from each other's register to claim or
refuse intimacy and rank. Ostensive silence is a move: a withheld
answer must change the next line. Space dialogue tags; prefer action
beats. ECP: every exchange changes information, power, or relation,
or it is cut—except low-stakes exchanges that build reader attachment
or reveal ordinary routine, which are exempt from change-or-cut.
Never let dialogue carry exposition both speakers know.
"""},
    "emotional-storytelling": {"sensory-emotion.md": """# Sensory emotion sheet
Objective correlative: one concrete sensory anchor carries the
feeling; do not name the emotion after showing it. Appraisal 5-tuple:
goal relevance, congruence, agency, coping potential, norm fit.
Leerstellen understatement: leave the gap the reader fills; the
strongest beat is often the unsaid one. Psychic distance: zoom in
for climax, pull back for aftermath. Contrast and low intensity:
warm or neutral ordinary beats are allowed and required so later
pressure actually lands; vary intensity across the full range rather
than holding scenes at constant peak. Anti-cliche: ban stock body
metaphors (heart pounding, breath caught) unless the voice owns them.
"""},
    "plot-architecture": {"traditions.md": """# Plot traditions sheet
3-Act: setup, confrontation, resolution. Freytag: exposition,
rising, climax, falling, denouement. Kishotenketsu: introduction,
development, twist, reconciliation (no required conflict). 7-Point:
hook, plot turn 1, pinch 1, midpoint, pinch 2, plot turn 2,
resolution. Save the Cat!: 15 beats, catalyst and break-into-two
early, dark night before finale. TRIPOD proportions: tension,
revelation, intimacy, pace, obstacle, decision tracked per act.
Pick one primary tradition per book; mixing is a proposal, not drift.
Opening contract (all traditions): label every node with a beat kind
(baseline, attachment, inciting, escalation, aftermath, climax,
resolution, other) and place at least one baseline or attachment node
before the first inciting node in syuzhet order—showing ordinary
routine, one relationship in action, and the small stake disruption
will break. Order matters, not word count: slow burn may spend a
whole first chapter on baseline; thriller may ground in 300 words.
Skipping grounding requires an explicit author opening_waiver in the
plot graph, never the agent's convenience.
"""},
    "line-editing": {"ai-pattern-governance.md": """# AI-pattern governance sheet
P90 masterwork triage: a pattern is protected when masterworks use it
above the 90th percentile (voice, keep), legal-but-optional when it
is neutral craft (author chooses), pathological when it clusters
with other markers and flattens voice (cut). LAMP 7 idiosyncrasies:
sentence-length variance, punctuation habits, contraction rate,
pronoun density, metaphor source domain, paragraph shape, dialogue
tag habits. Line edits are surgical SEARCH/REPLACE variants with
churn <= 0.15; full rewrites erase voice and are refused.
"""},
}

REFERENCES.update({
    "story-ideation": {"premise-forks.md": """# Premise forks sheet
A premise fork is protagonist + wound + central conflict + cost of
failure, in one sentence each. Generate 2-3 causally distinct forks,
never cosmetic variants. Test each fork: can it generate 30 scenes
without repeating a beat? Does the wound make the conflict personal?
Reject placeholder stakes (save the world) unless the cost lands on
a named relationship. The author picks; the agent never picks silently.
"""},
    "character-engineering": {"psych-engine.md": """# Psych engine sheet
HEXACO gives trait distribution, CAPS gives if-then behavior rules,
voice register gives surface speech, prohibitions give hard limits.
Want is external and conscious; need is internal and denied; the lie
connects them. Every major character needs a false belief seeded in
the epistemic ledger at story start. Voice anchors are verbatim
sample lines, never paraphrased summaries.
"""},
    "worldbuilding": {"rule-costs.md": """# Rule costs sheet
Every world rule states what it does, what it costs, and how it
fails (Sanderson). A rule without a cost is a plot hole waiting.
Invariants stay under the 1,500-token always-active budget; detail
lives in bible places and is retrieved just-in-time. Travel time,
scarcity, and who controls access are constraints, not flavor.
"""},
    "scene-writing": {"scene-anatomy.md": """# Scene anatomy sheet
Hook, orient, connect inside 150 words; time/space anchor in the
first two sentences. Opening exception: the first scene of a book or
new arc grounds the reader in ordinary life and relationship before
the major problem lands. Order matters, not word count: slow burn may
spend a whole first chapter on baseline; thriller may ground in 300
words. Goal, conflict, outcome: a scene changes information, power,
or relationship, or it is cut—except baseline and attachment scenes,
which change what the reader knows and cares about (that counts as
change). Declare beat_type in the scene spec; ch-01/sc-01 may not be
inciting, escalation, or climax without an explicit author
opening_waiver (never agent convenience). No exposition block over
120 words. End on a turn, decision, or new question. Write in one
unified pass; revision is a separate regime.
"""},
    "prose-composition": {"rhythm.md": """# Rhythm sheet
Vary sentence length deliberately; three same-length sentences in a
row read as machine cadence. Paragraph shape is pacing: short for
impact, long for immersion. Prefer concrete verbs over adverb
stacks. Read dialogue aloud in your head; if breath runs out, the
line is too long. Rhythm serves the POV character, not a template.
"""},
    "continuity-management": {"ledger-discipline.md": """# Ledger discipline sheet
Facts are bitemporal: story validity and transaction time are
separate axes. Retcons inherit the original valid-from; temporal
transitions start at the scene. Quoted false statements are beliefs,
never canon contradictions. Every operation cites accepted prose.
When in doubt, NOOP and ask; a missing fact is cheaper than a wrong one.
"""},
    "manuscript-evaluation": {"issue-taxonomy.md": """# Issue taxonomy sheet
Blocker: causality or continuity breaks. Major: scene does not
change anything, motivation is unreadable, or grounding/attachment is
missing before conflict (unless waived explicitly by the author,
never agent convenience). Minor: rhythm, echo, local clarity. Note:
taste. Evidence is a verbatim quote or it is not an issue—with one
exception: absence evidence naming the position (e.g., no
ordinary-life scene before word N, or no baseline/attachment node
before inciting) is valid for missing grounding. Cluster shared root
causes; suppress minor noise when a blocker exists on the same scene.
No scores, no probabilities.
"""},
    "developmental-editing": {"macro-ops.md": """# Macro operations sheet
MOVE_SCENE, MERGE_SCENES, DELETE_SCENE, SPLIT_CHAPTER. Each proposal
names target, rationale, and obligation impact. Developmental work
happens before STRUCTURAL_FREEZE; after freeze, causal impossibility
escalates back instead of being patched at line level. No sentence
polish in this regime.
"""},
    "genre-positioning-and-tropes": {"positioning.md": """# Positioning sheet
BISAC categories and comp titles describe shelf neighbors, not
sales forecasts. Persona cluster (commercial vs literary) sets
pacing and prose expectations. Tropes are contracts with the reader:
name which are honored, subverted, or refused. Bestseller
probability claims are refused outright.
"""},
    "epistemic-syuzhet-scheduler": {"reveal-scheduling.md": """# Reveal scheduling sheet
Fabula is what happened; syuzhet is the order the reader learns it.
Schedule reveals so each answer opens a sharper question. A reveal
before any character could know it is a leak; a reveal after the
reader stopped caring is waste. Opening-chapter reveal budget: allow
at most one major revelation per opening chapter until reader
attachment is established (order, not a fixed word count—slow burn may
spend a whole first chapter on baseline; thriller may ground in 300
words). Track belief, canon, and reader planes separately for every
scheduled fact.
"""},
    "copyediting-and-proofreading": {"mechanical-checks.md": """# Mechanical checks sheet
Unbalanced quotes, double spaces, repeated words, inconsistent
names and numbers, tense slips in narration. Copyediting fixes
mechanics only; voice rewrites belong to line editing with author
approval. When a mechanical fix changes meaning, flag, do not fix.
"""},
    "retention-and-hook-auditor": {"hooks.md": """# Hooks sheet
Chapter endings earn the next chapter: a decision, a reversal, a
question with stakes. Openings re-anchor time, place, and desire
fast—and at book or arc starts, ground the reader in ordinary life
and relationship before hooking with the major problem (order, not a
fixed word count; slow burn may spend a whole first chapter on
baseline, thriller may ground in 300 words). Opening-chapter reveal
budget: at most one major revelation per opening chapter until
attachment is established. Recovery beat: after a crisis chapter, the
next chapter carries an aftermath or attachment beat before new major
escalation, unless explicitly waived by the author (never agent
convenience). Opening contract is enforced, not diagnostic-only; when
craft_flags.serial is true, a chapter ending without a hook signal is
a failing problem, not a warning. Retention is measured by open
obligations and unresolved turns, not by cliffhanger count. A hook
the next chapter ignores is a broken promise.
"""},
    "writers-room-ensemble": {"ensemble.md": """# Ensemble sheet
The writers room proposes; the single writer writes. Ensemble
output is options with trade-offs, never prose. Prose-length
proposals are rejected because they smuggle in a second writer and
flatten voice. Dissent is recorded, not averaged away.
"""},
    "series-recap-and-retcon": {"retcon.md": """# Retcon sheet
Recap only what the reader has been shown; spoilers in a recap are
leaks. Before any retcon, compute the dependency blast radius:
which scenes, beliefs, and obligations cite the fact. Retcons are
proposals with citations and human approval, and history stays
bitemporally auditable.
"""},
})

EXCLUDES = {
    "story-ideation": "drafting scenes, editing prose, canon changes",
    "character-engineering": "plot structure, scene prose",
    "worldbuilding": "character arcs, dialogue",
    "plot-architecture": "prose drafting, line edits",
    "scene-writing": "canon promotion, structural changes, critique",
    "dialogue-subtext": "standalone dialogue rewrites detached from beats",
    "emotional-storytelling": "plot causality, continuity facts",
    "prose-composition": "structural moves, fact extraction",
    "continuity-management": "prose style, premise changes",
    "manuscript-evaluation": "rewriting prose, canon mutation",
    "developmental-editing": "sentence polish, line edits",
    "line-editing": "structural changes, full-passage rewrites",
    "genre-positioning-and-tropes": "bestseller probability claims",
    "epistemic-syuzhet-scheduler": "prose drafting",
    "copyediting-and-proofreading": "voice rewrites, structural edits",
    "retention-and-hook-auditor": "canon facts, prose rewrites",
    "writers-room-ensemble": "single-writer prose drafting",
    "series-recap-and-retcon": "unapproved canon changes, spoilers",
}

_CHECKER = '''#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["plotloom"]
# ///
"""Deterministic checker for {name} ({skl}).

Usage: {script} <file> [--workspace WS] [--spec SPEC] [--before FILE] [--dry-run]
Prints JSON; exit 0 pass, 1 schema/runtime, 2 usage, 3 domain violation.
Delegates to plotloom.validators so the skill gate and the CLI
gate are the same code.
"""
import json, sys
from pathlib import Path


def main(argv):
    args, kw, dry = [], {{}}, False
    it = iter(argv[1:])
    for a in it:
        if a in ("--workspace", "--spec", "--before", "--obligations"):
            kw[a[2:]] = next(it, None)
        elif a == "--dry-run":
            dry = True
        else:
            args.append(a)
    if dry:
        print(json.dumps({{"skill": "{skl}", "ok": True, "dry_run": True}}))
        return 0
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if args else 2
    try:
        from plotloom.validators import VALIDATORS
    except ImportError:
        print(json.dumps({{"skill": "{skl}", "ok": False,
                           "problems": ["plotloom not installed"]}}))
        return 1
    ws = kw.pop("workspace", ".")
    try:
        result = VALIDATORS["{skl}"](Path(ws), Path(args[0]), kw)
    except Exception as e:
        print(json.dumps({{"skill": "{skl}", "ok": False,
                           "problems": [str(e)]}}))
        return 1
    print(json.dumps(result))
    return 0 if result["ok"] else 3


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
'''


def render_skill(skill) -> str:
    """Render one portable SKILL.md from its definition tuple."""
    skl, name, desc, trigger, inputs, procedure, outputs, gates, _script = skill
    lines = [
        "---",
        f"name: {name}",
        "description: " + json.dumps(
            f"{desc} Excludes: {EXCLUDES.get(name, 'other skills')}."),
        "license: MIT",
        "compatibility: agentskills.io portable core; Hermes, Claude Code, Codex",
        "metadata:",
        f'  skl: "{skl}"',
        '  harness: "plotloom"',
        "allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)",
        "---",
        "",
        f"# {name} ({skl})",
        "",
        "## When to use",
        trigger,
        "",
        f"Excludes: {EXCLUDES.get(name, 'other skills')}.",
        "",
        "## Inputs",
        *[f"- {i}" for i in inputs],
        "",
        "## Procedure",
        *[f"{n}. {step}" for n, step in enumerate(procedure, 1)],
        "",
        "## Outputs",
        *[f"- {o}" for o in outputs],
        "",
        "## Gates",
        *[f"- {g}" for g in gates],
        "",
        "## Invariants",
        "- At most 3 active skills per turn; no recursive skill-to-skill calls.",
        "- Canon (Tier 1) changes only through .harness/proposals/ with human approval.",
        "- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.",
        "",
    ]
    return "\n".join(lines)


def render_checker(skill) -> str:
    """Render the PEP 723 checker script for a skill."""
    skl, name, *_rest, script = skill
    return _CHECKER.format(name=name, skl=skl, script=script)
