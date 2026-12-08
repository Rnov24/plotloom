---
id: char-elena
type: character
status: canon
sources:
  - ref: books/book-01/raw/ch-01/sc-01-arrival.md#p01
    note: Arrival establishes voice, compass, and brother's impounded boat
psych_engine:
  arc_type: positive
  wound: "Left the harbor at seventeen after her father's drowning was ruled an accident she never believed"
  lie: "If she keeps her hands clean and her distance, the town cannot implicate her"
  want: "Free her brother's boat and clear his name"
  need: "Accept that clearing Tomas means exposing what he actually did"
  hexaco_dist: {H: [0.78, 0.10], E: [0.42, 0.15], X: [0.35, 0.12], A: [0.48, 0.14], C: [0.86, 0.08], O: [0.64, 0.16]}
  caps_rules:
    - if: "an official number does not add up"
      then: "she recounts it aloud, slowly, until the other person reacts"
    - if: "someone she loves is implicated"
      then: "she goes quiet and methodical instead of arguing"
  voice_register: ["clipped harbor syntax", "arithmetic metaphors", "understated somatic tells"]
  prohibitions: ["never begs", "never gives didactic speeches", "never trusts a round number"]
epistemic_ledger:
  - fact_id: fact-ledger-forged
    status: knows
    learned_at: book-01/ch-03
    source: books/book-01/raw/ch-03/sc-01-notebook.md#p09
---
Elena Rostova, twenty-nine, chart copyist in the capital, back in Karstfall
for the first time in twelve years. She counts delays against tide tables
and trusts paper only when she can check its arithmetic herself. She still carries her father's cracked brass compass, and she has never once asked what really happened the night he drowned.
