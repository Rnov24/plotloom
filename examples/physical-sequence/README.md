# Physical sequence comparison

Two scenes test a locked door and a sealed letter changing hands.
Each model received the same preceding paragraph, goal, conflict
and outcome in both conditions. The baseline used a short continuation
instruction from the previous workflow. The updated condition used
Plotloom's rendered entry state, ordered actions and exit state. This is
a focused prompt comparison using the writer packet field. The models
received neither the full packet nor editorial feedback between variants.

Both local models were 3B instruct checkpoints in Q4_K_M quantization
under llama.cpp b13801. The sample uses seed 41, temperature 0.65 and
a 170-token output cap. Reproduce with
`python examples/physical-sequence/run.py` from the repository with
Plotloom installed and Qwen2.5 and Llama 3.2 servers listening on ports
8261 and 8262 respectively. [Case briefs](cases.json)

The numbered drafts preserve a first attempt at rendering the steps.
Qwen copied the list as output. In the bakery, Llama also wrote an
unnecessary transfer from Nell to herself. The final rendering groups
the notes in one short block, directs the model to write continuous
prose, and says unchanged details need no extra action.

## Raw drafts

| Model and scene | Baseline | Numbered prototype | Final rendering |
| --- | --- | --- | --- |
| Qwen bakery | [Before](qwen-bakery-before.md) | [Prototype](qwen-bakery-numbered.md) | [After](qwen-bakery-after.md) |
| Qwen archive | [Before](qwen-archive-before.md) | [Prototype](qwen-archive-numbered.md) | [After](qwen-archive-after.md) |
| Llama bakery | [Before](llama-bakery-before.md) | [Prototype](llama-bakery-numbered.md) | [After](llama-bakery-after.md) |
| Llama archive | [Before](llama-archive-before.md) | [Prototype](llama-archive-numbered.md) | [After](llama-archive-after.md) |

## Review criteria

For the bakery, Nell must unlock and open the door before Ada passes
through with the tray. The tray must reach the counter and the key
must stay with Nell. For the archive, Sami must pick up the envelope
from the desk and give it to Jo before she files it and shuts the drawer.
The envelope must remain sealed. Check for repeated entry action,
unearned transfers and changes in point of view or tense.

## Results

| Pair | Baseline | Final rendering |
| --- | --- | --- |
| Qwen bakery | Gives the key to Ada while she is holding the tray and skips her crossing. | Shows unlock, open, cross and set down in order. It leaves the key with its established holder by implication. |
| Qwen archive | Shows the required handoff and filing, with a tense shift. | Shows the same handoff and filing in past tense with the seal intact. |
| Llama bakery | Opens the locked door without unlocking it. | Shows Nell unlocking and opening it. Ada inexplicably loses her grip on the tray before the crossing and later sets it down. |
| Llama archive | Implies the envelope was filed and omits picking it up from the desk. | Shows the pickup, handoff and filing. The opening gives Sami a grip on the envelope before he picks it up, leaving an ambiguous starting position. |

Qwen's two updated drafts are 28 and 29 words against the requested
60–100. Llama's are 99 and 105 words. The comparison covers one sample
per condition per scene and is an editorial read, without blind
reviewers. The plan checker can expose impossible declared steps.
Physical mistakes in prose still require comparison with the previous
ending and state sequence.
