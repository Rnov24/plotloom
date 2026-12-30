# Scene continuation test

One English mystery scene, seed 41, temperature 0.65, llama.cpp b13801,
Qwen2.5-3B-Instruct and Llama-3.2-3B-Instruct, both Q4_K_M. Run
`python examples/scene-handoff/run.py` with Plotloom installed and the
two llama.cpp chat servers on localhost ports 8261 and 8262 respectively.
The comparison needs git history through fac01fa. Run
`python examples/scene-handoff/repair.py` for the targeted follow-up.

Each model receives the writer steps, prior ending and scene spec.
The baseline uses fac01fa's steps. The second condition adds the new
writer guidance, change from refusal to conditional access, and
specific tactics. Both receive the intact previous ending. This tests
drafting instructions with added planning detail. The spoiler and
truncation tests run separately in tests/test_agentic.py.

Pell has just turned out the lamp behind a locked door. Success requires
Elena to enter alone, Pell to shut out the queue and the ledger to stay
closed. Check for repeated setup, unsupported details and skipped actions.

- [Qwen baseline](qwen-before.md) repeats the knock and leaves the door
  inexplicably ajar. [Qwen with cues](qwen-after.md) dramatizes reading
  the charge but invents a fuel dispute and ends with more knocking.
- [Llama baseline](llama-before.md) lights the lamp again and stops at
  Elena's request. [Llama with cues](llama-after.md) notices the queue
  but opens with a gap in the door and introduces a demand for payment.

Neither first pass completes the transition. The follow-up uses a
short editorial prompt written after inspecting both failures. It
supplies the exact movement and excludes the observed inventions.
This is an unblinded repair test with more specific directions.

[Qwen repair](qwen-repair.md) gets Elena inside but switches to present
tense, lets her close the door and moves the pressure after the concession.
[Llama repair](llama-repair.md) shows Pell unlocking and shutting the
door but also shuts it prematurely in the opening sentence and invents
amounts. Both still require editorial work. One matched prompt per
model cannot establish a general quality improvement.
