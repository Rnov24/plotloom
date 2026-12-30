# Does the opening earn its first turn?

Two local 3B models drafted the same [harbor mystery opening](brief.md) with the previous Plotloom guidance and with the new opening-act sequence. The brief and generation settings stayed fixed within each pair. The new condition adds only the guide's four planning steps. Each condition is one seeded prose generation.

## Read the model outputs

These are the raw responses. Read A and B before scrolling to the key if you want to compare them without knowing which prompt was used.

| Model | Opening A | Opening B |
| --- | --- | --- |
| Qwen 2.5 3B | [A](qwen/A.md) | [B](qwen/B.md) |
| Llama 3.2 3B | [A](llama/A.md) | [B](llama/B.md) |

## Key and close reading

| Model | Previous | New | What happened |
| --- | --- | --- | --- |
| Qwen | A | B | A begins with ordinary boat prep but jumps to “when the harbor had impounded the boat.” The receipt moves from Tomas's pocket to Elena without an exchange. B starts with the receipt in Elena's pocket and the impoundment already known. B avoids that specific transfer error but calls the current week's dues a bill paid “months ago.” The new opening starts after the disruption and summarizes the relationship. |
| Llama | B | A | B opens on Tomas's work but introduces invented backstory and a mysterious letter. It stops at a threatened impoundment. A retains the impoundment and gives Elena a reason to take the stamped receipt, before ending as she turns to leave. Its abrupt sentence “The harbor impounded the Wren” still skips the moment either sibling learns or reacts. They do little together before the turn. |

None of the four first drafts plays out the transition from departure prep to the boat being stopped. The new condition improves part of Llama's chain of events and leaves key gaps on both models. Three drafts fell short of the requested 250–300 words. Llama's previous draft reached 269 words and still skipped the disruption itself.

## Repair

The guide now asks the writer to show the first sign of the disruption the viewpoint character can perceive, the immediate action it blocks, and how the character obtains the evidence that prompts their response. A scene spec can carry those beats in its existing fields. If the disruption happens elsewhere, its delivery on the page can still provide the missing link.

Both models received a targeted production brief with that sequence for a separate repair trial. These results test the concrete handoff on this case.

| Model | Repair output | What improved and what still jumps |
| --- | --- | --- |
| Qwen | [Repair · 324 words](qwen/repair.md) | The officer now interrupts the work in person and Elena retrieves the receipt from an established place. The narration announces the impoundment before the officer arrives, the receipt itself says the total is unpaid, and Elena gives it to the officer without a visible return. |
| Llama | [Repair · 307 words](llama/repair.md) | The siblings work side by side and the officer intervenes. The boat is already moving out of the harbor when he approaches on foot. The receipt moves from Tomas's pouch to Elena's hand, and a larger payment is treated as proof against charges that may cover something else. |

Both repairs make the interruption visible. Both still need a pass that follows physical position, object custody, and knowledge in order. The guide's review now checks those details and asks whether the evidence addresses the actual claim.

The [edited opening](editorial.md) also gives Elena an introduction. She copies charts in the capital and has returned to Karstfall after twelve years. Reading the water gives her a reason to hurry, and Tomas enters by handing her his net-mending needle. That exchange preserves what worked in Qwen's repair. The dates on the officer's notice then send Elena back to the receipt. This is an editorial rewrite using Elena's existing character sheet, separate from the model runs.
