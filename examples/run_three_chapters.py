#!/usr/bin/env python3
"""End-to-end 3-chapter run through the Plotloom gates.

Builds a real (small) novel workspace from scratch, then walks the
PRD pipeline: premise -> character -> world -> plot -> scene specs
-> bounded POV context -> drafts -> continuity ledger -> HITL
promotion to raw/ -> evaluation -> structural freeze -> line edit.
Every gate must pass; the script exits nonzero on the first failure
and prints a JSON report. Human approvals are explicit calls here,
standing in for the author at the Tier 2 gate.

Usage: python examples/run_three_chapters.py [workspace-dir]
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from plotloom import proposals, validators
from plotloom.context import assemble
from plotloom.indexer import build_index, search
from plotloom.lint import lint_workspace
from plotloom.scaffold import init_workspace

SECRET = "The harbor ledger was forged by the syndicate clerk"

CHAPTERS = [
    ("ch-01", "sc-01-arrival", "char-elena", 500, False, """\
The ferry from the mainland reached Karstfall harbor an hour late, and Elena Rostova counted the delay the way she counted everything, against the tide table nailed beside the customs shed. Salt wind cut through her coat. Gulls fought over fish scraps on the wet stones, loud enough to cover the harbor bell.

She had one bag, a brass compass with a cracked face, and a letter from the harbor office saying her brother's boat had been impounded for unpaid dues. The letter was three weeks old. Tomas had written nothing since.

"You're the sister," the customs man said, not looking up from his stamp. "Boat's at pier nine. Dues office opens at eight."

"Pier nine is the far one," Elena said.

"Far one," he agreed, and stamped her landing card twice, as if the second stamp could make the first one true.

She walked the length of the quay with her bag banging against her knee. The planks were slick, dark with rain that had stopped an hour before, and the whole harbor smelled of tar and cold iron. Fishing boats knocked against their moorings in a slow rhythm. Somewhere a winch complained, stopped, complained again.

Tomas's boat, the Wren, sat low at pier nine with a chain through her cleat and a paper notice wired to the mast. Elena read the notice twice. Impounded for harbor dues, it said, in the clerk's neat hand, and under that a sum that made her laugh once, without humor. Tomas owed more than the boat was worth. Tomas, who paid his debts early and apologized to creditors for the inconvenience of being owed.

She put her palm flat against the hull. The wood was cold and rough with salt. "What did you do," she said quietly, to the boat, to her brother, to the empty pier.

A boy with a bucket stopped a careful distance away. "You can't take her out," he said. "Chain's the harbor's."

"I know whose chain it is," Elena said. "Where's the dues office?"

"Old customs house. But the clerk won't see anyone before eight, and he won't see the Wren's people at all. He told my father so."

Elena looked at the notice again, at the neat handwriting, at the sum. Something in the numbers sat wrong, the way a familiar face sits wrong in a crowd. She folded the letter from the harbor office into her pocket, next to the compass, and started back along the quay toward the old customs house, walking faster than the wet planks deserved.

The dues office door was locked, but lamplight showed under it, and through the salt-fogged glass she could see a man at a high desk, writing. She knocked. The writing stopped. After a moment the lamp went out, and the harbor bell rang eight over the water, and Elena stood in the cold with her hand still raised, understanding that whatever Tomas owed, the man inside was afraid of the arithmetic."""),
    ("ch-02", "sc-01-clerk", "char-elena", 550, True, """\
The clerk's name was Ivo Pell, and he kept his office the way a man keeps a confession, with everything in order and nothing where a visitor could reach it. Elena sat where he pointed, on a stool with one short leg, and watched him align the ledger, the inkwell, and his own hands in a row.

"Your brother's account," Pell said. "Harbor dues, pier fees, winter storage. The sum is the sum."

"Read me the entries," Elena said.

"That isn't customary."

"Neither is turning your lamp out when someone knocks."

His hands, which had been so carefully aligned, moved the inkwell a finger's width to the left. "I was finishing for the day."

"At eight in the morning."

"The harbor keeps harbor hours, Miss Rostova."

She set her brother's letter on the desk, the one from the harbor office, and turned it so he could read it. "This says three weeks of dues. Your notice on the mast says eleven. One of these papers is lying, and paper doesn't lie by itself."

"You accuse the office of error."

"I accuse the office of arithmetic," Elena said. "Show me the ledger and I'll apologize to the arithmetic."

Pell looked at the door, though the door was shut, and then at the window, though the glass was fogged with salt. When he spoke again his voice had dropped, and the careful order of the desk seemed to embarrass him. "Your brother came here in October. He asked questions about the syndicate berths, the deep-water ones. He wrote things down."

"Tomas writes everything down. It's his worst quality."

"He wrote down hull numbers," Pell said. "Dates. Which boats unload at night and which manifests don't match the holds. Then he left the notebook with me. For safekeeping, he said. As if I were a safe place."

Elena kept her face still with an effort that hurt. "Where is it?"

"Where he left it. Under the floor of his boat, in the oilskin wrap, where he told me it would be if anyone came asking with his face or his sister's." Pell's mouth did something that was not a smile. "You have his face, Miss Rostova. God help you both."

"And the dues?"

"The dues are a chain," Pell said. "Chains are cheaper than courts. The syndicate wanted the Wren held and your brother frightened, and I am a man with a pension and a bad heart, so I held the boat and frightened nobody. Ask me if I'm proud."

"I don't care if you're proud," Elena said, and was surprised to find it true. "I care whether the notebook is still under that floor."

"It was yesterday," Pell said. "The harbor master sends a man to check the chain each evening. Yesterday he stayed aboard longer than a chain needs."

Elena stood. The stool rocked on its short leg and settled. Outside, the bell rang the half hour, and gulls cried over the fish market, and the whole ordinary morning went on being ordinary, which felt like a kind of lie the town told itself.

"Mr. Pell," she said at the door, "if the notebook is gone, I'll come back and we'll do the arithmetic together. All of it. Out loud."

"I expect you will," he said, and aligned his hands again, and did not turn the lamp back on."""),
    ("ch-03", "sc-01-notebook", "char-elena", 600, False, """\
The harbor master's man came at dusk, as Pell had said, with a lantern and a ring of keys and the unhurried walk of someone paid by the hour. Elena watched from the fish shed across the pier, where the smell of salt and old ice soaked into her coat, and counted his minutes aboard the Wren. Four. A chain needs one.

When he had gone she waited until the lantern was a small, swinging light at the far end of the quay, and then she went down the ladder to the boat with her heart going hard and her hands steady, the way her father had taught her to board in a swell.

The cabin smelled of lamp oil and damp wool. Tomas kept his life in labeled tins, his tools oiled, his charts rolled in a canvas tube. Nothing had been ransacked. That was the first wrong thing. A search leaves a room looking searched. This room looked tidied by someone who knew where everything belonged.

The floorboard by the bunk lifted the way Pell had described, on a hinge of leather. Under it, in the dark bilge space, lay the oilskin wrap, and inside the wrap, Tomas's notebook, dry and intact and heavier than paper should be.

Elena sat on the bunk and read by the light of the harbor lamp through the porthole, turning pages with care. Hull numbers. Dates. Night unloadings at the syndicate berths, holds that did not match manifests, weights that changed between the pier scale and the customs scale. Her brother had not been investigating the syndicate. He had been keeping its books, in duplicate, in his own hand, with his own neat columns.

On the last written page the columns stopped mid-row. Under them, in pencil, in handwriting that hurried for once in his life, Tomas had written a single line. The harbor ledger was forged by the syndicate clerk, and I signed the copy. Ask Pell who holds the original.

She read it three times. The boat knocked softly against the pier. Water moved under the hull, dark and patient, and somewhere above her a gull cried once and was quiet.

Her brother was not a victim of the syndicate's arithmetic. He was part of it, and he had known it, and he had left the proof where his sister would find it if she came with his face, which meant he had known she would come, which meant some part of Tomas had wanted the truth carried by hands cleaner than his own.

Elena wrapped the notebook again in its oilskin. Then she unwrapped it, took out the last page with the pencil line, and folded that page into her pocket beside the cracked compass. The rest she left under the floor, exactly as found, because a tidied room and a missing notebook would tell the harbor master's man everything, and she was done giving this town information for free.

On deck the night air was cold enough to sting. The chain on the cleat was harbor iron, heavy and honest. She thought about Pell aligning his hands on his desk, and about her brother aligning his columns, and about how the men in this story kept their guilt in rows.

"All right," she said to the empty pier, to the boat, to Tomas wherever he was. "Now we do the arithmetic out loud."

She climbed the ladder to the quay and walked toward the old customs house, where a lamp, this time, was already burning."""),
]


def write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def build(root: Path) -> dict:
    if root.exists():
        shutil.rmtree(root)
    init_workspace(root, "The Harbor Ledger")
    write(root, "books/book-01/planning/premise-contract.json", json.dumps({
        "id": "premise-main",
        "logline": "A mapmaker's sister returns to a harbor town to free her "
                   "brother's impounded boat and finds he kept the smuggling "
                   "syndicate's secret second set of books.",
        "genre": "mystery", "protagonist_id": "char-elena",
        "central_conflict": "Elena must expose the syndicate's forged harbor "
                            "ledger without destroying the brother who signed it.",
        "theme": "Loyalty to a person versus loyalty to the truth about them.",
        "target_words": 80000, "pov": "third-limited", "tense": "past",
        "ending_type": "bittersweet",
        "non_goals": ["No omniscient narration", "No bestseller claims"],
    }, indent=2))
    write(root, "series/bible/characters/char-elena.md", """\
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
""")
    write(root, "series/locked/world-invariants.json", json.dumps({
        "id": "world-invariants",
        "invariants": [
            {"id": "rule-ledger", "rule": "Harbor dues are settled only against the "
             "official ledger; no ledger entry, no legal debt.",
             "cost": "Whoever controls the ledger controls every boat in harbor.",
             "failure_mode": "A forged entry chains a boat as surely as iron."},
            {"id": "rule-tide", "rule": "Deep-water berths are usable only within "
             "two hours of high tide.",
             "cost": "Night unloadings must be timed, logged, and crewed.",
             "failure_mode": "A mistimed boat grounds in view of the whole quay."},
        ]}, indent=2))
    write(root, "books/book-01/planning/plot-graph.json", json.dumps({
        "id": "plot-main",
        "opening_waiver": {
            "approved_by": "example-author",
            "reason": "Legacy 3-chapter demo fixture starts in medias res at Elena's arrival",
        },
        "nodes": [
            {"id": "evt-arrival", "kind": "inciting", "fabula_time": 1,
             "syuzhet_order": 0, "causal_parents": []},
            {"id": "evt-clerk", "kind": "escalation", "fabula_time": 2,
             "syuzhet_order": 1, "causal_parents": ["evt-arrival"]},
            {"id": "evt-notebook", "kind": "climax", "fabula_time": 3,
             "syuzhet_order": 2, "causal_parents": ["evt-clerk"]},
        ]}, indent=2))
    write(root, "series/bible/threads/obligations.json", json.dumps({
        "id": "obligations-main", "obligations": [
            {"id": "thr-notebook", "kind": "chekhov_prop", "status": "bound",
             "setup_at": "book-01/ch-02", "target_payoff_window": "book-01/ch-03",
             "camouflage_function": "Presented as evidence against the syndicate"},
            {"id": "thr-compass", "kind": "foreshadow_clue", "status": "accepted",
             "setup_at": "book-01/ch-01", "target_payoff_window": "book-01/ch-08",
             "camouflage_function": "Keepsake from her father"},
        ]}, indent=2))
    write(root, "series/bible/state-ledger.json", json.dumps({
        "id": "state-ledger-main",
        "facts": [{"fact_id": "fact-ledger-forged", "statement": SECRET,
                   "story_valid_from": "book-01/ch-01",
                   "source_chunk_id": "books/book-01/raw/ch-03/sc-01-notebook.md#c000"}],
        "beliefs": [{"char_id": "char-elena", "fact_id": "fact-ledger-forged",
                     "status": "knows", "learned_at": "book-01/ch-03",
                     "source_chunk_id": "books/book-01/raw/ch-03/sc-01-notebook.md#c000"}],
        "reveals": [{"fact_id": "fact-ledger-forged",
                     "revealed_at": "book-01/ch-03"}],
        "item_states": [{"item_id": "obj-notebook", "state": "under-floor",
                         "at": "book-01/ch-01", "holder_id": "char-elena"}],
    }, indent=2))
    specs = {}
    beat_types = {"ch-01": "inciting", "ch-02": "escalation", "ch-03": "climax"}
    for ch, scene, pov, target, dialogue, prose in CHAPTERS:
        spec_rel = f"books/book-01/planning/{ch}/{scene}.yaml"
        waiver = (
            "opening_waiver:\n"
            "  approved_by: example-author\n"
            "  reason: Legacy 3-chapter demo fixture starts in medias res at Elena's arrival\n"
            if ch == "ch-01" else ""
        )
        write(root, spec_rel,
              f"id: {scene}\ncoordinate: book-01/{ch}\npov_character_id: {pov}\n"
              f"beat_type: {beat_types[ch]}\n{waiver}"
              f"goal: Advance the ledger mystery one irreversible step\n"
              f"conflict: The town's paper record contradicts itself\n"
              f"outcome: Elena commits further than she intended\n"
              f"target_words: {target}\n"
              f"craft_flags: {{dialogue_dominant: {str(dialogue).lower()}, "
              f"high_emotion: false}}\n"
              + ("withheld_fact_ids: [fact-ledger-forged]\n"
                 if ch != "ch-03" else "withheld_fact_ids: []\n"))
        specs[ch] = spec_rel
        write(root, f"books/book-01/drafts/{ch}/{scene}.md",
              f"---\nid: {scene}\ntype: scene\nstatus: draft\n---\n{prose}\n")
    return specs


def run(root: Path) -> dict:
    specs = build(root)
    steps = []

    def gate(name, result):
        steps.append({"step": name, "ok": result["ok"],
                      "problems": result.get("problems", []),
                      "warnings": result.get("warnings", []),
                      "metrics": result.get("metrics", {})})
        if not result["ok"]:
            raise SystemExit(json.dumps({"ok": False, "steps": steps}, indent=2))

    gate("SKL-001 premise", validators.validate_premise(
        root / "books/book-01/planning/premise-contract.json"))
    gate("SKL-002 character", validators.validate_character(
        root / "series/bible/characters/char-elena.md"))
    gate("SKL-003 world", validators.validate_world(
        root / "series/locked/world-invariants.json"))
    gate("SKL-004 plot", validators.validate_plot(
        root / "books/book-01/planning/plot-graph.json",
        root / "series/bible/threads/obligations.json"))
    gate("SKL-009 continuity", validators.validate_continuity(
        root / "series/bible/state-ledger.json"))

    build_index(root)
    for ch, scene, pov, _t, _d, _p in CHAPTERS:
        ctx = assemble(root, pov, f"book-01/{ch}", query="ledger harbor")
        leak = ch != "ch-03" and "fact-ledger-forged" in ctx["belief_facts"]
        steps.append({"step": f"context {ch}", "ok": not leak,
                      "belief_facts": ctx["belief_facts"],
                      "estimated_tokens": ctx["estimated_tokens"]})
        if leak:
            raise SystemExit(f"secret leaked into {ch} context")
        draft = root / f"books/book-01/drafts/{ch}/{scene}.md"
        gate(f"SKL-005 scene {ch}", validators.validate_scene(
            draft, root / specs[ch],
            withheld_statements=[SECRET] if ch != "ch-03" else None))
        gate(f"SKL-007 emotion {ch}", validators.validate_emotion(draft))
        gate(f"SKL-008 prose {ch}", validators.validate_prose(draft))
        if ch == "ch-02":
            gate("SKL-006 dialogue ch-02", validators.validate_dialogue(draft))
        # HITL promotion: stage, then the author approves.
        staged = proposals.stage(root, {
            "id": f"prop-{ch}", "kind": "draft_promotion",
            "source_path": f"books/book-01/drafts/{ch}/{scene}.md",
            "target_path": f"books/book-01/raw/{ch}/{scene}.md",
            "rationale": f"{ch} passed scene, emotion, and prose gates.",
            "citations": [specs[ch]], "status": "pending"})
        assert staged["ok"], staged
        decided = proposals.decide(root, f"prop-{ch}", approve=True)
        steps.append({"step": f"HITL promote {ch}", "ok": decided["ok"]})
        assert decided["ok"], decided

    write(root, ".harness/editorial_issues.jsonl", json.dumps({
        "id": "iss-pacing-ch02", "severity": "minor", "category": "pacing",
        "location": "book-01/ch-02", "evidence": "Office scene is dialogue-heavy "
        "by design; watch the next chapter's ratio.", "stet_lock": False,
        "status": "open"}) + "\n")
    gate("SKL-010 evaluation", validators.validate_evaluation(
        root / ".harness/editorial_issues.jsonl"))

    hashes = {}
    for ch, scene, *_ in CHAPTERS:
        rel = f"books/book-01/raw/{ch}/{scene}.md"
        hashes[rel] = hashlib.sha256((root / rel).read_bytes()).hexdigest()
    write(root, "books/book-01/planning/structural-signoff.json", json.dumps({
        "structure_locked": True, "scene_hashes": hashes}, indent=2))
    gate("SKL-011 developmental freeze", validators.validate_developmental(root))

    before = root / "books/book-01/raw/ch-01/sc-01-arrival.md"
    edited = before.read_text(encoding="utf-8").replace(
        "an hour late", "nearly an hour late")
    after = write(root, "books/book-01/drafts/ch-01/sc-01-arrival-line-edit.md",
                  edited)
    gate("SKL-012 line edit", validators.validate_line_edit(
        root, before, after, stet_spans=["the man inside was afraid of the arithmetic"]))

    lint = lint_workspace(root)
    steps.append({"step": "lint workspace", "ok": lint["ok"],
                  "errors": lint["errors"], "warnings": lint["warnings"],
                  "issues": lint["issues"]})
    build_index(root)
    future = search(root, "forged syndicate clerk", until="book-01/ch-01")
    leaked = [h["path"] for h in future if "/ch-03/" in h["path"]]
    steps.append({"step": "search no future leak", "ok": not leaked,
                  "leaked": leaked})
    ok = all(s["ok"] for s in steps)
    return {"ok": ok, "workspace": str(root), "chapters": 3,
            "total_words": sum(len(p.split()) for *_x, p in CHAPTERS),
            "steps": steps}


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else \
        Path(__file__).parent / "three-chapter-run"
    report = run(target)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(0 if report["ok"] else 1)
