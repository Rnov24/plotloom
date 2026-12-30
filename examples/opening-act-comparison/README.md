# Opening-act comparison

Qwen2.5-3B-Instruct and Llama-3.2-3B-Instruct each receive the same
[story brief](brief.md) and previous Plotloom opening guidance. The
new condition adds the four planning steps from the opening-act
reference. Both conditions receive the same prose instructions. The
run uses the guide's concrete steps without its worked example, so
the new condition has no sample prose or additional story facts.
This measures the effect of adding that guidance in one drafting
call. It does not compare separate planning or revision budgets.

The A/B labels swap across models. We read for visible relationship
and stakes before the impoundment, how the impoundment reaches the
characters, and whether Elena's decision follows from evidence the
reader has seen. Read the drafts before opening the condition key
if you want to compare them without seeing the prompt assignments.
The [results](results.md) include the first drafts, the condition
key, two targeted repair runs, and an editorial example. Their
adjacent JSON files preserve the exact prompts.

To repeat the run, use the repository's Python environment and two
local llama.cpp chat servers. The original run uses build b13801
and Q4_K_M GGUF weights for both models.

```sh
python examples/opening-act-comparison/run.py /tmp/plotloom-opening
```

The runner saves the drafts and exact prompts, plus reported model,
seed, temperature, token usage, and finish reason. One sample per
condition helps identify specific problems on this brief. More
seeds and readers are needed to compare general writing quality.
