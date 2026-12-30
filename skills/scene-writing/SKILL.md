---
name: scene-writing
description: "Draft one scene in a single unified pass from its scene spec and bounded POV context. Use per queued scene. Excludes: canon promotion, structural changes, critique."
license: MIT
compatibility: agentskills.io portable core; Hermes, Claude Code, Codex
metadata:
  skl: "SKL-005"
  harness: "plotloom"
allowed-tools: Read Write Edit Bash(python3:*) Bash(uv:*)
---

# scene-writing (SKL-005)

## When to use
Scene spec queued in .harness/scene_queue.json.

Excludes: canon promotion, structural changes, critique.

## Inputs
- scene-spec YAML
- bounded POV context and preceding scene ending
- author style sheet and approved voice anchors if available
- current draft and evidenced issues for revision

## Procedure
1. Hydrate context; load at most 2 conditional reference sheets (<=1,500 tokens).
2. For a pivotal beat, use references/creative-selection.md to test distinct ways of staging it before drafting. Record the selected local action in creative_direction and the intended response in reader_effect when useful.
3. Honor the opening contract. For the first scene of a book or arc, ground the reader in ordinary life and a relationship before the major problem lands, unless the author explicitly waives it. Let the pace suit the book.
4. When a physical_sequence is supplied, start from its entry state. Stage its actions in order and finish with its exit state. Verify the change in the prose before handing it over.
5. Open a story or arc through voice, place, action, or premise. Let a local custom or physical constraint affect what someone can do. Across the opening beats establish the POV character's place in this world and what they need right now. Let an action or perception show something distinctive about them before the disruption.
6. When a scene continues directly, locate the people and objects at the previous ending. Open on the next action or perception. Show any move or transfer that matters to the scene.
7. Read the scene spec, POV context, and author craft guidance before writing. Use the style sheet and sanctioned voice samples to choose narrative distance, diction, and cadence. Extract techniques from samples without reusing their phrases or story facts. If guidance is absent, take cues from the POV and genre.
8. Find the scene's spine before drafting. Identify what carries over from the previous scene, what the POV character is doing now, and what choice, discovery, or shift in attachment changes the reader's expectations. Arrange beats so each reaction grows out of something the reader can track.
9. Make the planned choice belong to this character. Draw on their habits, competence, and obligations to other people. When a world rule matters, show what it lets someone do, what it costs, or who can enforce it. Give a setup detail a job in the present scene and keep later payoffs outside the POV.
10. Use the scene spec's creative_direction as the selected way to stage the scene. Use reader_effect to guide what the reader can infer, hope for, or question at the end. Let action, detail, and omission create that effect. For a consequential scene without a selected direction, consider a direct, a more revealing, and a more restrained staging of the same approved beat. Choose the one best supported by the character, story evidence, and author taste.
11. When given performance cues, show each person's tactic in a specific request, refusal or action. Let pressure force a change of approach. For value_shift, let the reader experience the difference between before and after through what someone can now do or risk. Keep the labels off the page. Continue from the last physical action in the preceding text.
12. Draft in one voice. Pick details the POV would notice because of their work, desire, or immediate problem. Give each speaker a reason for how they answer, evade, or stay silent. Spend time on consequential moments and compress routine movement. Let a changed action, line, or physical consequence land before ending. If a line only names the relationship or emotion the reader just inferred, try the passage without it. Once a character has decided, move to what they do and what it costs. Keep another hesitation only when something changes their options.
13. Let the POV name a feeling plainly when the admission matters. Check whether gesture, sensation and setting all repeat it. Give other people reasons to speak beyond explaining the theme. Leave room for the reader to judge competing motives.
14. Follow a thought, exchange, or perception through the paragraph. Read its last sentence into the next opening. Restore a missing cue when a shift in time, speaker or focus leaves the reader guessing. Keep deliberate cuts.
15. Reread the draft once before delivery. Check where the reader first knows who is doing what, whether the middle beats follow, and what has changed by the end. Repair the earliest unclear link before polishing sentences. Look for generic images, repeated sentence patterns, stock bodily reactions, and narration that explains an effect the prose has already earned. Fix only what weakens this scene. Preserve purposeful repetition, dialect, ambiguity, and the author's unusual phrasing.
16. Before returning prose, find the sentence where the approved outcome happens. If it only appears as a plan, intention, or summary, play the action on the page. Check that any object's state at the ending follows the actions shown.
17. For a revision, use the current draft and address the supplied problems in order of impact. Preserve the passages and effects in passages_to_preserve, along with unaffected beats and successful lines. Keep the scene spec, POV limits, and approved outcomes in force. Return only the prose.
18. When story_end is true, follow this ending guidance. This scene ends the work. Give the approved outcome and its consequences room to register. Respect deliberate uncertainty. Read the last paragraph without its final sentence and keep that sentence if it earns its effect. Avoid adding a hook for another installment. For a continuing scene, let a consequence, question or changed relationship carry into the next scene. A quiet change can be enough.
19. Never reveal a withheld_fact_id or anything outside Belief[POV].
20. Write drafts/ch-XX/sc-YY-<slug>.md; append the scene delta to the scratchpad.
21. Run scripts/check_scene_card_compliance.py with --spec <spec>.

## Outputs
- books/*/drafts/ch-*/sc-*.md
- scene delta (scratchpad)

## Gates
- beat_type compliance (ch-01/sc-01 may not be inciting/escalation/climax without explicit author opening_waiver)
- Word count within +/-15% of target
- Zero withheld-fact leaks
- Single writer only

## Invariants
- At most 3 active skills per turn; no recursive skill-to-skill calls.
- Canon (Tier 1) changes only through .harness/proposals/ with human approval.
- Tier 0 (AGENTS.md, craft/, series/locked/) and Tier 3b (books/*/raw/) are read-only.
