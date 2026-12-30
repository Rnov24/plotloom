"""SKL-001..SKL-012 portable skill definitions (PRD SKL-004).

Each skill renders to .agents/skills/<name>/SKILL.md with the 6-field
agentskills.io frontmatter, plus a deterministic PEP 723 checker in
scripts/. Bodies stay well under the 500-line cap.
"""
from __future__ import annotations

import json

from .craft import CONTINUATION, DRAFTING_STEPS, STORY_END

# id, name, description, trigger, inputs, procedure, outputs, gates, script
SKILLS = [
    ("SKL-001", "story-ideation",
     "Turn a rough novel idea into a validated premise contract. Use at project start or when the premise changes.",
     "New project, or premise-contract.json missing/invalid.",
     ["author idea (any form)", "craft/positioning-brief.json if present"],
     ["Start with the author's premise and identify whose ordinary life is disrupted, what they stand to lose, and what kind of experience the book promises.",
      "When the premise is open, offer 2-3 forks that differ in whose choice drives the story, what makes it costly, or what the ending could resolve. Let the author pick. If the premise is settled, develop it in place.",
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
      "Ground the wound in a formative cost or lesson suited to the book. Identify a strategy that serves the character in ordinary life and a relationship where the same strategy costs them something.",
      "Give important supporting characters an aim of their own and a reason to help, resist, or walk away. Show a recurring relationship through an exchange of work, attention, status, favors, or care before the crisis.",
      "Develop one private pleasure, ambition, embarrassment, or principle that changes a decision on the page. For recurring relationships, track the last exchange that changed trust and the behavior it makes possible next. Place future changes in planning and use evidence from accepted scenes for established history.",
      "Add HEXACO distribution, CAPS if-then rules, voice register, and prohibitions. Turn labels into observable choices. Try the same request from a trusted person and a stranger, and distinguish how the character responds and speaks to each.",
      "Seed the epistemic ledger with what they know, suspect, or falsely believe at story start. Put future turning points in the beat sheet, which is kept out of the writer's POV context.",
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
     ["Define the rules that constrain choices in this story. For each invariant, record the rule, who bears its cost, and what happens when it fails. Establish any exception the plot relies on before it resolves a problem.",
      "Keep world-invariants.json under the 1,500-token always-active budget.",
      "For each key place, show how people get through an ordinary day. Pick a routine, a material constraint such as travel time or scarce labor, and someone who controls access. Give people with different stakes different ways to deal with the same rule.",
      "Choose the first scene where each important rule changes what someone can do. Reveal it through an attempt, a transaction, or a consequence the POV can witness. Keep history and specialist detail in the relevant bible entry for use when the story calls for it.",
      "For groups that affect the story, plan what they do this week if the protagonist stays home. Link that action to work, resources, custom, or internal disagreement. Reveal its consequences through what reaches the POV.",
      "Run scripts/check_world_budget.py."],
     ["series/locked/world-invariants.json (proposal)", "series/bible/places/loc-*.md"],
     ["Invariants within token budget", "No rule without a cost"],
     "check_world_budget.py"),
    ("SKL-004", "plot-architecture",
     "Build the fabula DAG, syuzhet order, beat sheet, and obligations. Use after ideation, character, and world basics.",
     "SKL-001..003 validated (relaxed for purely introspective works).",
     ["premise-contract.json", "character sheets", "world invariants"],
     ["Use references/opening-act.md to plan the opening through the protagonist's first consequential response. In the beat sheet, identify the ordinary behavior, relationship, and stake the disruption changes.",
      "Lay out event nodes with kind (baseline, attachment, inciting, escalation, aftermath, climax, resolution, other), fabula_time, syuzhet_order, causal_parents.",
      "Opening contract: place a baseline or attachment node before the first inciting node in syuzhet order, showing the protagonist in an ordinary routine, one relationship in action, and the small stake the disruption will break. An inciting, escalation, or climax node may not be first without an author-approved opening_waiver (approved_by, reason) recorded in plot-graph.json—a waiver is the author's explicit choice, never the agent's convenience. The contract is order, not a fixed word count (a slow burn may spend a whole first chapter on baseline; a thriller may ground in 300 words).",
      "Check the DAG is acyclic and every node is reachable from a root node.",
      "For a novel, follow each thread across the middle in reading order. Note who acted offstage, where the reader last saw the thread, and how its return alters the main action or our reading of it. At the end of each arc, compare promised and delivered changes. Reserve room for the consequences of the climax before closing the volume.",
      "For each major turn, use the beat sheet to name the earlier choice or condition that makes it possible, what changes at the turn, and which later choice it affects. Escalate by changing the available options, the cost of a choice, or what the reader understands. Let consequential turns have an aftermath.",
      "Give each major payoff an earlier setup with a purpose in its own scene. Revisit the setup only if the return changes its meaning, raises its cost, or gives the reader needed evidence. Register formal obligations with setup_at, target_payoff_window, and camouflage_function where relevant. Keep within the existing obligation cap.",
      "Trace the turning points backward from the ending. If a decisive choice, reveal, or exception needs a missing prerequisite, put it in an earlier scene. Merge or cut beats that repeat the same pressure and result. Preserve quiet beats that deepen attachment, provide recovery, or change what the reader notices.",
      "Use references/narrative-choices.md for a pivotal turn. Compare who causes it or when the reader understands it. Record the chosen version and its effect in the beat sheet.",
      "Across adjacent beats, check for repeated scene functions and emotional intensity. Vary among discovery, competence, intimacy, negotiation, aftermath, and other functions that serve this book. Track what the reader has grounds to expect and where the promise changes or pays off.",
      "Group beats that belong in one scene into a scene spec. Use the initial beat_type for a one-shot and mark the final scene of a complete work with story_end: true. Use goal for the POV's immediate aim, conflict for the specific friction, and outcome for the local change that carries forward. Include only the setup or payoff the writer can portray at that point.",
      "Run scripts/validate_plot_dag.py."],
     ["planning/plot-graph.json", "planning/beat-sheet.json", "series/bible/threads/obligations.json"],
     ["Acyclic causal DAG",
      "Opening contract satisfied (baseline/attachment before inciting, or explicit author opening_waiver)",
      "Obligations capped and scheduled"],
     "validate_plot_dag.py"),
    ("SKL-005", "scene-writing",
     "Draft one scene in a single unified pass from its scene spec and bounded POV context. Use per queued scene.",
     "Scene spec queued in .harness/scene_queue.json.",
     ["scene-spec YAML", "bounded POV context and preceding scene ending",
      "author style sheet and approved voice anchors if available",
      "current draft and evidenced issues for revision"],
     ["Hydrate context; load at most 2 conditional reference sheets (<=1,500 tokens).",
      "For a pivotal beat, use references/creative-selection.md to test distinct ways of staging it before drafting. Record the selected local action in creative_direction and the intended response in reader_effect when useful.",
      "Honor the opening contract. For the first scene of a book or arc, ground the reader in ordinary life and a relationship before the major problem lands, unless the author explicitly waives it. Let the pace suit the book.",
      "When a physical_sequence is supplied, start from its entry state. Stage its actions in order and finish with its exit state. Verify the change in the prose before handing it over.",
      *DRAFTING_STEPS,
      "When story_end is true, follow this ending guidance. " + STORY_END + " " + CONTINUATION,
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
      "Use a gesture when it changes how a line reads or clarifies who acts. Let a quick exchange run without stage directions when voices are clear.",
      "Check each speaker against voice_register and prohibitions."],
     ["dialogue audit notes / conditional reference sheet"],
     ["No standalone dialogue rewrite detached from beats"],
     "check_dialogue.py"),
    ("SKL-007", "emotional-storytelling",
     "Shape emotional beats through voice, action, sensation, or direct admission. Use when craft_flags.high_emotion or a climax reads flat.",
     "high_emotion scene, or flat-climax audit.",
     ["scene spec appraisal vector", "character psych engine"],
     ["Name the appraisal (goal relevance, congruence, agency, coping, norm fit).",
      "Use the language of this POV. Try direct admission, sensory detail, or avoidance and keep what reveals the most here.",
      "Vary intensity across the full range, including low intensity; warm or neutral ordinary beats are allowed and required for contrast."],
     ["emotion audit notes / conditional reference sheet"],
     ["No plot-structure changes from this skill"],
     "check_emotion.py"),
    ("SKL-008", "prose-composition",
     "One polish pass on a fresh scene draft for rhythm and clarity without changing outcomes. Use right after scene-writing, round 0 only.",
     "Completed SKL-005 draft, revision_round == 0.",
     ["draft scene", "craft/style-sheet.md", "voice profile"],
     ["Use references/rhythm.md to read across paragraph breaks. Clarify whose perception or action carries each transition and vary sentence length where pace or emphasis calls for it.",
      "Cut explanation that repeats an earned effect. Preserve purposeful repetition, dialect, free indirect discourse, and unusual phrases supported by the author's voice anchors.",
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
      "Run isolated critics (plot, continuity, voice) blinded to author/date metadata; critics must check grounding and attachment before conflict (missing grounding is a Major issue unless waived by the author). At chapter or arc scale, trace major turns to their earliest visible setup, check which choices changed after a turn, and cite any repeated beats or missing aftermath that weaken the effect.",
      "Use plot-architecture/references/narrative-choices.md to compare turns across the supplied pages. Cite a repeated solution only if it weakens the intended effect.",
      "For a complete work, compare the first and last paragraphs. Trace the main promise through the middle to its payoff or deliberate ambiguity. Cite the point where a thread stalls or a resolution needs earlier support. Never require another hook at story_end.",
      "For an opening act, read from the first page through the first consequential response using the review questions in plot-architecture/references/opening-act.md. Check reader-visible evidence of the relationship, the disruption's cost, and why the protagonist takes that next step.",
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
      "Find the earliest repair for an unearned turn. Check for a missing motive, a world constraint the reader has yet to encounter, or a consequence skipped between scenes. Trace any proposed move through what the POV and reader will know at the new position.",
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
      "Write reader_promise in the author's terms. Name the experience the opening offers and what later chapters should develop or deliver. Sanity-check it against the premise and the author's intended genre.",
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
      "When story_end is true, check the central payoff and final impression even for a serial finale. Otherwise follow the continuing chapter guidance below.",
      "For continuing chapters, read the ending and identify what the reader carries forward, with a quote and its effect. For a serial chapter, confirm that a pending desire, question, consequence, or promise earns the next installment. Quiet turns qualify when the text gives them weight.",
      "Run scripts/check_hooks.py with --spec <spec>."],
     ["hook audit notes"],
     ["Opening contract enforced at book/ch-01 starts (baseline/attachment before inciting/escalation/climax, or explicit author opening_waiver)",
      "Serial endings receive an editorial review of what carries forward",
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
When speakers repeat a known fact, give them a reason such as
accusation, reassurance, or testing a shared memory.
"""},
    "emotional-storytelling": {"sensory-emotion.md": """# Sensory emotion sheet
Who can admit the feeling, to whom, and at what cost? Consider the
goal at stake, who caused the change, what the character can do, and
which social expectations matter. Choose a form the voice can sustain.

> I was jealous of the baby. I had expected to be jealous of his wife.

The admission makes the surprise legible. A trembling hand could
suggest several different feelings here.

> She put the baby's photograph face down before she dialed.

This version leaves the motive open. It needs a context in which
that uncertainty serves the scene.

Read nearby emotional peaks together. If each arrives with a change
of breathing, a bodily metaphor and weather that echoes the mood,
try keeping the most revealing cue alone. Keep strong physical detail
when sensation itself matters. Let the world carry on with its own
business. A repeated phrase can be a deliberate refrain. Word counts
alone cannot decide which treatment works.
"""},
    "plot-architecture": {
        "narrative-choices.md": """# Narrative choices

Use this when planning a turn or reviewing a complete arc that feels
predictable. Pick the question that matters most to these pages. For
a miniature, one change of emphasis may be enough.

## Compare alternatives before committing

Hold the premise and author constraints fixed. Sketch the obvious
version in one line. Change one decision below and name the difference
a reader would experience. Keep the simpler version if it earns the
desired effect. In a locked scene, propose larger changes to the author
and draft only the approved outcome.

- **Agency.** Who else wants something here? Follow their pursuit until
  it helps, limits, or bypasses the protagonist. What can the protagonist
  still choose? A person can be right about the facts and unfair in
  how they use them. Let someone with a stake see the cost differently.
- **Time.** Separate what happened from when the reader learns it.
  Compare chronological disclosure with revealing a consequence first.
  Which earlier gesture changes meaning after the reveal? If a shift
  earns its place, give the reader a cue to when and where they are.
  Track event time, presentation order and character knowledge separately.
- **Threads.** Find a secondary pursuit that would continue if the
  central conflict ended today. Could its result complicate the main
  choice or offer a different answer to the same question? Give the
  thread its own stakes. A single line of action can carry a whole story.
- **Narrator and world.** Who does the narrator imagine listening?
  What can these people take for granted, argue about or misremember?
  Use a shared song, local institution or particular text only when it
  matters to the exchange and fits the setting. Verify real references.
  Preserve established distance and voice.
- **Ending.** Distinguish what happened, what someone thinks it means,
  and what the reader can judge. Try stopping before the sentence of
  reconciliation or insight. Restore it if the narrator earns a new
  perception, a sharper irony or a necessary answer.

## Worked alternative

Suppose an older sister has been paying the younger one's rent in
secret. The plan calls for the younger sister to discover the payments
and return the key.

In one version the older sister confesses. The younger returns the key
and explains that independence matters more than comfort.

In another, the landlord asks which sister should receive the deposit.
The younger hands back her key and asks him to send the money to her
sister. Earlier she insisted on getting every receipt in her own name.

The landlord has his own practical reason to speak. The receipts can
now read as a bid for dignity. The refund might be gratitude, anger
or both. Choose this version if divided loyalties matter. Choose the
confession if the real risk is speaking honestly after years of silence.

## Review across scenes

Compare several turns from the manuscript. For each, jot down who
caused the change, what the reader had reason to expect, and what
became newly understandable. If the same solution recurs, quote two
instances and explain whether repetition builds a pattern or gives
away the next turn. Propose the smallest repair at its earliest cause.
Keep this comparison in planning. Send the writer only the selected
local action and reader effect.
""",
        "opening-act.md": """# Opening act

From the first page through the protagonist's first consequential
response, show what the reader can care about, what disrupts it, and
what the protagonist does next.

## Plan the sequence

1. Choose what the reader meets first. A place, voice, action, or
   premise can open the story. Pick a world detail that affects what
   people can do. Let the protagonist's history shape what they notice.
   Establish the rest across several beats.
2. Put one relationship to work. Let two people make a request, keep
   a promise, disagree, or trade a favor. Show what one expects from
   the other and give the other person a reason to respond in their
   own way. A short exchange can carry the setup.
3. Find the point of contact with the disruption. Identify what it
   interrupts, takes away, or makes newly possible. Show the first
   sign the POV sees or hears and what that sign stops them doing.
   If the event happens elsewhere, show how they learn of it.
4. Give the protagonist a first response shaped by what they know.
   Put the evidence or conversation that changes their mind before
   the choice. If they need an object, show how they get it. Play
   out their next action and give the next section a direction.

Use the beat sheet to connect setup, disruption, response, and
consequence. In the scene spec, give the writer the immediate task,
the visible or audible interruption, and the action that ends the
scene. Include any handoff the action depends on. Use the graph
for causal dependencies. Keep future explanations in planning.

Let genre, voice, and reader promise set the pace. A fast opening can show
trust through one competent exchange under routine pressure. A
slower opening can let expectations build across several scenes,
each with a purpose of its own. The Plotloom opening contract puts a
baseline or attachment beat before the inciting beat unless the
author approves an `opening_waiver`. If the book opens on the
disruption, record where the reader will gain the grounding they need.

## Worked revision from The Harbor Ledger

The existing opening tells Elena that Tomas's boat was impounded
almost immediately. The clerk scene and notebook revelation already
follow a clear chain of evidence. The weak link is what the siblings
stand to lose before the impoundment becomes a mystery.

One possible revision opens on a routine payment. Tomas insists on
paying a small bill early even though he could use the money. Elena
helps him check the total, and they disagree over which expense can
wait. The exchange gives his habits a cost and shows why she trusts
his accounts. When the harbor claims he missed his dues, Elena has
a specific reason to check the numbers herself. Her questioning of
the clerk then takes her toward evidence that can change her view
of her brother. This is a proposed setup, separate from existing canon.

## Review the pages in reading order

- Before the disruption, who is the protagonist in this setting,
  what are they trying to do, and what makes their approach their own?
- What has one person come to expect from another? Point to the
  exchange that establishes it. A label in the plan or a backstory
  paragraph may leave this expectation unclear on the page.
- Can you point to what first tells the character that the plan
  has changed? What does it cost them before they learn why?
- Why does the protagonist make this particular choice now? Which
  earlier fact, desire, or habit makes it plausible? What option
  changes as a result?
- At each scene break, what question, action, or consequence carries
  through? Look at the last action on one page and the first action
  on the next. Name any missing step that forces the reader to guess
  how the character got there.

Check where people and objects are, who knows what, and whether
the evidence answers the claim.

Cite the earliest weak link and propose the smallest repair that
serves the author's pace. Try strengthening an existing exchange,
moving a prerequisite earlier, or showing a missed reaction before
adding a whole scene. Name a passage worth preserving when it already
does useful work. Keep deliberate mysteries open while making the
protagonist's immediate aim and cost readable. If the reviewer only
has an excerpt, identify which earlier setup remains unverified.

The plot checker verifies labels and ordering. Judge attachment,
surprise, and momentum from the pages.
""",
        "traditions.md": """# Plot traditions sheet
3-Act: setup, confrontation, resolution. Freytag: exposition,
rising, climax, falling, denouement. Kishotenketsu: introduction,
development, twist, reconciliation (no required conflict). 7-Point:
hook, plot turn 1, pinch 1, midpoint, pinch 2, plot turn 2,
resolution. Save the Cat!: 15 beats, catalyst and break-into-two
early, dark night before finale. TRIPOD proportions: tension,
revelation, intimacy, pace, obstacle, decision tracked per act.
Pick one primary tradition per book; mixing is a proposal, not drift.

## Setup and payoff example

- Establish: During evening boarding, Iona quietly adds her sister's name
  to the crew roll so she can ride home. The favor shows who can
  travel for free and what the sisters do for each other.
- Develop: During a flood, the harbor office uses the roll to assign
  emergency shifts. The same favor now has a cost.
- Pay off: Iona can correct the roll and expose the favor, or let her
  sister miss the evacuation boat. Her choice changes who will trust
  her with the roll after the harbor reopens.

In the graph, connect the favor and flood to the shift assignment
and the resulting choice. In the beat sheet, track what the reader
understands about the roll at each appearance. In an early scene spec,
include only the immediate purpose and visible consequences of the
favor. A payoff can also be a recognition or reversal in a quiet scene.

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
Write a sentence that includes the protagonist, the immediate
disruption, and the choice with a cost. Make each fork change a
cause, such as who acts or which commitment the character might break.
Test whether the premise can sustain several distinct pressures at
the intended length. Name one person, habit, place, or future the
reader can see the protagonist risk losing. The author chooses
among forks when the premise is still open.
"""},
    "character-engineering": {"psych-engine.md": """# Psych engine sheet
HEXACO gives trait distribution, CAPS gives if-then behavior rules,
voice register gives surface speech, prohibitions give hard limits.
Use the want for what the character pursues and the need for what
their usual strategy leaves unmet. The lie can be a once-useful
assumption that has outlived its circumstances. A flat arc can test
a conviction through increasing cost.

For example, a ferry clerk who believes a favor is safest when nobody
owes it aloud records exceptions as routine paperwork. With her
sister she offers practical help before asking what is wrong. In
front of a supervisor she answers with exact times and entries.
Those are choices a writer can dramatize. Voice anchors give short
sample lines, and the epistemic ledger records what she actually
knows or believes at the start.
"""},
    "worldbuilding": {"rule-costs.md": """# Rule costs sheet
Separate world rules from local practice and rumor. Put stable
constraints in the 1,500-token invariant budget and place-specific
detail in bible entries. Distinguish what a rule says from who can
enforce it and who can afford to comply.

For example, a crew roll grants free ferry passage. The office can
also summon anyone on it for emergency work. A clerk saves her sister
a fare with one entry, and an office that relies on the entry can
call in a favor the sister never agreed to. Show the roll at work
before its second use matters, with a different reaction from the
clerk, her sister, and the office.
"""},
    "scene-writing": {
        "creative-selection.md": """# Creative selection

Use this before a scene that changes a relationship, reveals an
important fact, delivers a payoff, or sets the direction of an arc.

1. Name the fixed facts, approved outcome, POV limits, and the
   experience the author wants the reader to have.
2. Sketch three distinct ways the beat could happen. Give each one
   line that names an action and its cost or consequence. Try a direct
   response, a revealing response, and an understated or surprising
   response. Skip a recap of the brief.
3. Set aside choices that depend on an unearned fact, violate a
   constraint, or sound wrong for the character. Among the remaining
   choices, ask which draws on established behavior, makes the most
   of this setting, fits the author's taste, and leaves the richest
   consequence. A plain answer can be the strongest choice.
4. Record the selected action in one line. Put any short rationale
   below that line. Keep the comparison in the beat sheet.
   Put the selected local staging in the scene spec's
   `creative_direction`. In `reader_effect`, record what the reader
   brings in (`entering`), what changes (`leaving`), and what has
   momentum past the scene (`carry_forward`). Treat these as
   hypotheses. Keep future reveals and rejected options in planning.
   Check the selection against the previous scene and known facts
   before adding it to the packet. If it depends on an invented fact,
   skips the decision, or stops before making a usable selection,
   choose a supported option or use the approved beat as written.
   A usable direction gives the writer an action and the visible
   cue that motivates it.

## Worked example

Established facts. Iona smooths over arguments with favors. Her sister
depends on the ferry, and her sister has already refused unsolicited
help. Crew ride free and can be summoned for emergency shifts. The
approved outcome is that Iona enters her sister on the crew roll.
The author wants affection with an edge of intrusion.

- Direct. Iona offers the free ride aloud and enters the name after
  her sister reluctantly agrees. The choice reads as a negotiation.
- Revealing. Her sister counts her fare on the counter. Iona pushes
  the coins back and writes the name before her sister can object.
  The reader sees how quickly care becomes a decision made for her.
- Understated. Iona makes the entry off the page. At the gangway her
  sister notices that nobody asks her to pay. This favors unease and
  would work if the reader already understood Iona's habit.

Choose the second version for this book's stated intent. The coins
give the favor a practical reason to happen now. The sister can pocket
them, leave them lying there, or react in another way supported by the
spec. Each reaction gives the reader something different to carry
forward. The later emergency can stay out of the scene.

At chapter review, record one grounded observation about curiosity,
attachment, suspicion, hope, dread, or fatigue where it matters.
Compare what the ending seems to promise with what the next opening
does. If the reader already understands the implication, test cutting
the explanatory line. Keep direct emotion when the narrator would
name it or the line adds something the action alone cannot convey.

For Iona, a sister who leaves her coins on the counter can register
displeasure while still accepting the ride. A line explaining that she
resents the favor may close an ambiguity the author wants to keep.
The next scene can develop that tension by showing whether she asks
for a favor again, even before the roll has any further consequence.
""",
        "scene-anatomy.md": """# Scene anatomy sheet
A reader can enter through a place, a voice, a problem, or a
relationship. Give the next sentence something to develop. Introduce
the people and world as they become relevant. A first scene grounds
ordinary life and a relationship before major conflict unless the
author approves an opening_waiver. Label the opening beat in beat_type.
A one-shot can move from grounding through resolution in one scene.

Give the POV a reason to notice the next thing. Place essential
information before the reader needs it to interpret a choice. Carry
a changed expectation through the middle. A second attempt should
reflect what happened on the first. Let pauses and digressions earn
their place through voice, pleasure, intimacy or a new perspective.

When a scene continues, check the next opening against this ending.
For story_end, test whether the final paragraph lets the consequence
register, including when the future stays open.
"""},
    "prose-composition": {"rhythm.md": """# Paragraphs and rhythm

Read one paragraph aloud. Where does attention travel? Listen for
the stress at sentence ends. A subordinate clause can delay a fact,
a list can accumulate pressure, and repeated syntax can make a small
departure audible. Keep the pattern while it is doing that work.

Try moving the break one sentence earlier or later. Which thought
gets the emphasis? Start a fresh paragraph when the speaker changes
unless the chosen form establishes another convention. A paragraph
can hold action, reflection and history together when a single
perception connects them. Length alone tells little about pace.

Example of a missing link

> The ovens were cold. Nell sent the apprentices home.
>
> By noon she had sold every loaf.

If the point is her ingenuity, show the means before the result.

> The ovens were cold. Nell sent the apprentices home for their
> mothers' largest frying pans.
>
> By noon there was a queue down the lane for griddle bread.

If the sale is meant to seem impossible, keep the cut and let the
next passage register that impossibility. Respect the intended effect.
At the end of a piece, listen for a sentence that repeats the previous
one in abstract terms. Try ending a beat earlier.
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
For story_end, including the last installment of a serial, compare
the main promise with the final consequence. Identify which uncertainty
the author leaves alive and what the reader can now understand.
A new hook is optional. The guidance below is for continuing chapters.

Continuing chapter endings earn the next chapter: a decision, a reversal, a
question with stakes. Openings re-anchor time, place, and desire
fast—and at book or arc starts, ground the reader in ordinary life
and relationship before hooking with the major problem (order, not a
fixed word count; slow burn may spend a whole first chapter on
baseline, thriller may ground in 300 words). Opening-chapter reveal
budget: at most one major revelation per opening chapter until
attachment is established. Recovery beat: after a crisis chapter, the
next chapter carries an aftermath or attachment beat before new major
escalation, unless explicitly waived by the author (never agent
convenience). The structural checker enforces the opening contract.
For serial endings, quote the moment that earns anticipation and name
the next question, desire, or consequence it creates. A closing door
may leave nothing pending. A quiet reply may overturn the reader's
understanding of an entire relationship. Check how the next chapter
develops that change when the opening is available.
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
