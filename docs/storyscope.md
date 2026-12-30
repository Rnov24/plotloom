# Applying StoryScope to fiction editing

Russell and colleagues studied which narrative choices distinguish
human and model authorship. They used 10,272 short stories from Books3,
inferred prompts from those stories, and generated counterparts with
Claude, DeepSeek, Gemini, GPT and Kimi. Their pipeline assigned 304
features per story. A classifier using narrative features achieved
93.2% macro-F1 on the binary attribution task. The study measured
source attribution. Reader enjoyment, literary merit and the effects
of Plotloom's editing advice remain open questions.

[StoryScope, version 6, sections 2 and 4 and appendix I](https://arxiv.org/abs/2604.03136v6)

## What changes in Plotloom

The figures below come from Table 16. They describe feature assignments
across the corpus. Each editorial question is a Plotloom adaptation.

| Observation | Editorial question |
| --- | --- |
| Narrators explained themes in 77% of model stories and 52% of human stories. | If the narrator's conclusion disappeared, what would readers lose? Keep commentary that exposes a bias or changes the scene. |
| Protagonist choice drove 69% of model resolutions and 46% of human resolutions. | Who else has enough at stake to change the outcome? What remains for the protagonist to decide? |
| Model stories more often used bodily expression for emotion (81% versus 38%). | Does the physical detail reveal something a plain admission would miss? Does the admission itself put someone at risk? |
| Human stories more often framed protagonists as morally mixed (59% versus 38%). | Who reasonably disputes the protagonist's account of a good deed? Can the reader see the cost? |
| Human stories scored higher on delayed disclosure and reinterpretation after surprise. | Which earlier moment reads differently on a second pass? Would changing the order sharpen that experience? |

The opening results complicate a common prescription. Model stories
already scored slightly higher on spatial grounding and investment
before a threat. In the harbor example, listing more objects on the
quay would do little for Elena. Knowing which tide mark her father
taught her to watch gives the reader both a relationship and a
deadline. That is the purpose of the existing opening guidance.

In section 4.2, line edits on 278 Gemini stories shifted attribution
macro-F1 from 95.5% to 93.9%. Plotloom now asks about agency, disclosure
and consequences before polishing sentences. A linear mystery, a
didactic fable and a story about physical pain can each have good
reasons to keep the patterns the study describes.

## Limits and evaluation

The prompts were reconstructed from published fiction. The two groups
had different writing and editing conditions. Feature assignment used
a model, with a human agreement check on 240 items across 12 stories
(Table 7). Transferring the findings to long novels, one-shots or
additional models is an editorial hypothesis. The emotion checker
reports recurring vocabulary for review. Its four-use threshold is a
local heuristic, independent of the paper's measurements.

For an A/B test, hold the premise, length, voice and approved outcome
fixed. Blind readers to the drafting condition. Ask which version made
a decision more credible, which earlier detail gained meaning, and
where the reader felt overdirected or lost. Accept ties and cite the
passages. Compare both versions against the intended genre effect.

[Worked alternatives](../skills/plot-architecture/references/narrative-choices.md) · [Blind comparison protocol](creative-evaluation.md)
