# plan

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
