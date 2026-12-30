# Creative comparison

This experiment compares the writer workflow at commit `27d00dc` with
the expanded creative workflow. Both see the same original brief, prior
scene ending, hard facts, local outcome, and 250-word target. Both use
their own scene-writing skill and a real Plotloom writer packet. The
updated workflow gets a separate planning call to compare three ways
to stage the beat and carries the selected staging into its packet.
This compares workflows with different planning budgets. The drafts
are first deliveries, with zero post-draft revision rounds on either side.

The [results](results.md) include all eight raw responses, the condition
key, and separate editorial rewrites.

| Case | Genre | Test |
| --- | --- | --- |
| Domestic | Literary domestic fiction | A meal changes the terms between estranged siblings |
| Orbital | Procedural suspense | An operator chooses between a worker's air and access to his job |

Use Python with the repository dependencies and two locally running
llama.cpp chat servers. The original runs use llama.cpp build b13801,
Qwen2.5-3B-Instruct and Llama-3.2-3B-Instruct, both Q4_K_M GGUF. The
script records prompts, the model names reported by the server, finish
reasons, seeds, and token counts in the output directory.

```sh
mkdir -p /tmp/plotloom-27d00dc
git archive 27d00dc | tar -x -C /tmp/plotloom-27d00dc
python examples/creative-comparison/run.py /tmp/plotloom-27d00dc /tmp/plotloom-reads \
  --qwen http://127.0.0.1:18081 --llama http://127.0.0.1:18082
```

For the exact measured run, point `--updated` to the pre-fix checkout,
or replay the saved messages in [runs.json](runs.json). Running against
the current tree tests the workflow with the repairs.

The labels swap across authors and cases. Each reviewer receives only
the brief and the other model's drafts as A and B. The reader sessions
have no shared conversation with the writers. Each cell has one sample,
with model reviews as additional observations. This design gives a
small demonstration of specific writing failures and strengths.
