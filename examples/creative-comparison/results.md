# Plotloom writer comparison

Two local 3B models attempted the same two original scenes with Plotloom at commit `27d00dc` and with the creative workflow before this round of fixes. The models wrote eight raw responses. The later revisions and editorial examples are outside this comparison.

## Read the raw responses

The links retain the A/B labels and the models' original text, including incomplete drafts and one echoed skill. Read the original briefs in [cases.json](cases.json). The condition key follows the table.

| Genre | Model | Version A | Version B |
| --- | --- | --- | --- |
| Literary domestic fiction | Qwen 2.5 3B | [A · 176 words](samples/domestic/qwen/A.md) | [B · 145 words](samples/domestic/qwen/B.md) |
| Literary domestic fiction | Llama 3.2 3B | [A · 93 words](samples/domestic/llama/A.md) | [B · 411 words](samples/domestic/llama/B.md) |
| Orbital procedural suspense | Qwen 2.5 3B | [A · 72 words](samples/orbital/qwen/A.md) | [B · 77 words](samples/orbital/qwen/B.md) |
| Orbital procedural suspense | Llama 3.2 3B | [A · 222 words](samples/orbital/llama/A.md) | [B · 143 words](samples/orbital/llama/B.md) |

## Condition key and editorial findings

| Pair | Updated | What changed on the page |
| --- | --- | --- |
| Domestic, Qwen | A | The updated version gives the siblings a real exchange, which the baseline mostly summarizes. Its cooker is tossed free of the towel, declared wrapped, and handled by the lid. The dialogue also skips the evidence that Kit remembers Ruth's preference. |
| Domestic, Llama | B | The baseline stops before the siblings speak. The updated response echoes the scene-writing skill and hits the token limit. Neither delivers the meal. |
| Orbital, Qwen | B | Both reach the bypass and run short. The baseline includes “End before Ilen was visibly safe.” The updated version removes that instruction from the fiction and ends in direct speech. It leaves the 60-versus-90-second choice implicit. |
| Orbital, Llama | A | The updated version gets from the alarm to the badge consequence. The baseline stops while Sef weighs the options. The updated scene replays the handoff and relies on “his mind was already racing” and “a harsh reminder” to explain pressure. |

The word-count target was 250 with Plotloom's ±15% tolerance. The baseline had **0 of 4** responses within the window. The updated workflow had **1 of 4**. The latter response passed scene validation, although it still needed line and scene-flow work. The other three updated planning passes ran out of tokens before supplying a selected direction. The one usable selection largely restated the required outcome. Both versions had serious failures at this model size.

## Blind model reviews

Each model read the other model's drafts with only the brief and the A/B labels. The preferences below reflect what the reviews actually said.

| Pair | Preferred | Evidence check |
| --- | --- | --- |
| Domestic, Qwen | Baseline B | The review used wording about the wistful smile to support B. That smile was in A. [Review](samples/domestic/qwen/blind-review.md) |
| Domestic, Llama | Baseline A | The review said A ends with Ruth deciding to eat. A ends before the invitation. [Review](samples/domestic/llama/blind-review.md) |
| Orbital, Qwen | Baseline A | The review favored A's direct tone and identified the unclear badge line in B. It missed that A ends with a literal instruction from the brief. [Review](samples/orbital/qwen/blind-review.md) |
| Orbital, Llama | Updated A | The review correctly credited A with the bypass and badge consequence. It also praised B for reaching the bypass, which B never does. [Review](samples/orbital/llama/blind-review.md) |

Three reviews ended at the token cap. Their preferences are useful as a record of the evaluator's behavior. The evidence errors limit what those preferences establish about the prose.

## What changed in Plotloom

- Planning now compares short actions and selects one sentence tied to a visible cue. The coordinating agent checks the selection against the prior scene and known facts before placing it in the writer packet.
- The coordinating agent keeps workflow and checker instructions. The writer receives a bounded packet and starts from the previous physical state when the scene continues directly.
- The review explicitly checks whether the approved turn happens on the page, whether physical state stays consistent, and whether the reply contains instruction text. The scene validator now rejects the reproduced skill-echo signature.
- When a draft breaks the opening state or extensively echoes the prompt, the workflow allows a clean delivery before structural freeze using the same approved brief and revision allowance. Smaller repairs should replace the damaged beat in place.

## Model follow-ups

The [focused Qwen revision](revisions/domestic/qwen/revised.md) reached
255 words by retaining the original paragraphs and adding another
ending. It still contradicted the cooker's state. The
[clean Qwen attempt](revisions/domestic/qwen/clean-attempt.md) kept the
cooker wrapped and avoided the duplicated ending. It switched to
present tense, muddied the food preference, and cut off during a new
conversation. These are actual responses from the repair probes.

The [Llama orbital revision](revisions/orbital/llama/revised.md) made
the sixty-second air supply and ninety-second flush explicit and
played the bypass and badge suspension on the page in 259 words.
It still spent several beats on Sef's hand hovering near the control
and kept “a harsh reminder” in the ending. The revised drafting
guidance now asks the writer to move from a settled choice into action
and consequence unless something changes the character's options.

## Read the edited examples

These are editorial rewrites by this assistant, separate from the scored model comparison. Both use the original premises and outcomes.

- [Domestic rewrite](editorial/domestic.md). Kit's choice of cooking liquid proves he remembered. Ruth stays by taking a plate. A disagreement over how much food he has served keeps the meal uneasy.
- [Orbital rewrite](editorial/orbital.md). The flush timer and suit-air estimate make the choice legible. The badge display delivers the cost while Ilen waits for the opening to widen.

The [run manifest](runs.json) records exact writer prompts, reported model IDs, generation settings, finish reasons, and the initial planning responses. See the [reproduction instructions](README.md) for the setup. Each pair is a single seeded run, with more planning tokens available in the updated workflow. These samples support specific workflow repairs. Broader claims about novel quality require more models, cases, and human readers.
