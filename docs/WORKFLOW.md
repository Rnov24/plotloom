# Managed fiction workflow

## Drive a scene from the CLI

Use these commands in a managed workspace after planning the scene.
Paths and proposal IDs are examples. Save the host agent’s replies
before passing them to `ingest`.

```sh
cd ~/my-novel

# 1. Build a bounded packet for the writer (POV-filtered context)
plotloom packet . scene-writer \
  books/book-01/drafts/ch-01/sc-01-arrival.md \
  --spec books/book-01/planning/ch-01/sc-01-arrival.yaml

# 2. Hand the packet to a subagent; save its Markdown result, ingest it
plotloom ingest . scene-writer \
  books/book-01/drafts/ch-01/sc-01-arrival.md result.md

# 3. Critique with three isolated critics (packets, then ingest each)
plotloom packet . continuity-auditor books/book-01/drafts/ch-01/sc-01-arrival.md

# 4. Extract facts after the scene; stages a canon proposal
plotloom packet . consolidator books/book-01/raw/ch-01/sc-01-arrival.md
plotloom ingest . consolidator books/book-01/raw/ch-01/sc-01-arrival.md ops.json

# 5. You decide
plotloom review . list
plotloom review . approve prop-ledger-book-01-ch-01
plotloom review . approve prop-line-book-01-ch-01 --variant v1_tight
```

Useful inspection commands:

```sh
plotloom context . --pov char-elena --at book-01/ch-01   # what she knows
plotloom search . "harbor ledger" --until book-01/ch-05  # no future leaks
plotloom audit .        # continuity error density (CED)
plotloom dome .         # structural conflict rules
plotloom pipeline . status
plotloom export .       # Markdown + EPUB + DOCX + PDF reading copies
plotloom export . --book book-01 --format webnovel # chapter ZIP
plotloom mcp .          # stdio MCP server for agent tools
```

## Set the book’s voice

In `craft/style-sheet.md`, give the writer a few choices it can make on
the page. For example, “Stay close to Mara in past tense. She notices
prices and workmanship before faces. Let warmth show in the favors
people do for each other.” Put short, author-approved prose samples in
the `anchors` array of `craft/voice-profile.json`. Choose samples safe
for any writer to see and keep plot notes in the appropriate planning
or canon files.

Use `reader_promise` in `craft/positioning-brief.json` for the experience
the book promises its reader. For pivotal scenes, compare different
ways to stage the beat using the [creative selection reference](../skills/scene-writing/references/creative-selection.md).
Record the chosen local action in the scene spec's `creative_direction`
and the intended reader response in `reader_effect`. Keep future
reveals and discarded directions in planning.

Scene-writer packets carry those preferences and the preceding
scene's ending when available. For revision, use
`plotloom packet . scene-writer <draft> --spec <spec> --problems <brief.json>`.
The file can contain an issues array or an object with `issues` and
`strengths`. Each strength has `evidence` and `effect`. The packet
carries the current prose and the passages the writer should preserve.
For chapter endings, use editorial judgment about what the reader
will carry forward. The checker verifies the structural contract.

Use the [blind comparison protocol](creative-evaluation.md)
to evaluate how those changes read on different models.

Use the [opening act guide](../skills/plot-architecture/references/opening-act.md)
to plan what the disruption interrupts and review whether the first
major choice follows from what the reader has seen.
