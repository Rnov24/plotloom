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
