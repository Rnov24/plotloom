# Longer scene repairs

Two scenes developed from the [short comparison](../physical-sequence/README.md),
with more room for hesitation, dialogue, and consequence. Both models
received the same 180-word target, with Plotloom's acceptance range of
153–207 words. The previous ending, objectives, and development material
were fixed for both conditions.

The initial drafts use the staging instruction from commit 3fe174e.
The revisions use the same model, the draft, and a short human editorial
brief based on actual continuity breaks. The revised packet adds a measured
word deficit when applicable, explicit states that survive a move, and
directions to replace the earliest contradiction. These are before and
after revisions with editorial input. The design cannot isolate the effect
of any single instruction or establish a general model improvement.

Both models ran locally through llama.cpp b13801. Qwen2.5-3B-Instruct
and Llama-3.2-3B-Instruct used Q4_K_M quantization, seed 41, temperature
0.65 and a 350-token generation cap. The raw replies are saved as Markdown.
Run the servers on localhost ports 8261 and 8262, then run
`python examples/long-handoff/run.py before` and
`python examples/long-handoff/run.py after`. Review any regenerated
first drafts before reusing the quoted issues in [reviews.json](reviews.json).

## Before and after

| Model and scene | First draft | Full-scene revision | Editorial result |
| --- | --- | --- | --- |
| Qwen bakery | [143 words](qwen-bakery-before.md). The tray shifts in Ada's hands after placement. | [188 words](qwen-bakery-after.md). Ada supports the tray until the counter, then the placement is described again. | [155 words](qwen-bakery-editorial.md). Replaces the repeated beat with an exchange after the placement. |
| Qwen archive | [102 words](qwen-archive-before.md). Sami releases the envelope after Jo files it. | [146 words](qwen-archive-after.md). The delayed release remains. | [183 words](qwen-archive-editorial.md). Expands the decision at the desk and tracks one transfer, filing and closure. |
| Llama bakery | [263 words](llama-bakery-before.md). Repeated crossing, spilled bread, and a cutoff. | [187 words](llama-bakery-after.md). One crossing and a complete ending. The bread still spills. | [181 words](llama-bakery-editorial.md). Nell holds the door and Ada sets the tray down level. |
| Llama archive | [262 words](llama-archive-before.md). Sami appears to grip the letter before picking it up. | [205 words](llama-archive-after.md). The pickup follows the pause. Jo's withdrawal is implicit. | [196 words](llama-archive-editorial.md). Jo sets the envelope down, clears the drawer and shuts it. |

The editorial column is a human-edited reading copy, available alongside
the unedited full-scene responses. Every editorial copy meets the same
153–207 word band. The raw Qwen archive rewrite finished at 116 words.
Its longer replacement reached the token cap mid-sentence. The assembled
file preserves that seam so it can be inspected. The raw Llama bakery
rewrite repeated the unlocking and also hit the cap. The bounded Llama
archive replacement restored the action order but switched to present
tense. The final editorial pass corrected those defects. The separate
replacement and assembly files identify exactly what came from the
models.

Reproduce the clean rewrites with `python examples/long-handoff/retry.py archive qwen`
and `python examples/long-handoff/retry.py bakery llama`. Run
`python examples/long-handoff/passage.py` to generate the bounded
replacement trials from the saved source files.
