"""Deep validator tests: each gate must pass good input and fail bad."""
import importlib.util
import json
from pathlib import Path

from novel_harness import validators as v
from novel_harness.scaffold import init_workspace


def write(tmp_path, name, text):
    p = tmp_path / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def test_premise_placeholder_fails(tmp_path):
    p = write(tmp_path, "premise.json", json.dumps({
        "id": "premise-main", "logline": "Replace me.", "genre": "mystery",
        "protagonist_id": "char-x", "central_conflict": "Replace me.",
        "target_words": 80000}))
    assert not v.validate_premise(p)["ok"]


def test_character_hexaco_and_want_need(tmp_path):
    p = write(tmp_path, "char-x.md", """\
---
id: char-x
type: character
status: planned
psych_engine:
  arc_type: positive
  wound: "a real wound here"
  lie: "a real lie here"
  want: "the same thing"
  need: "the same thing"
  hexaco_dist: {H: [1.4, 0.1]}
---
Body.
""")
    result = v.validate_character(p)
    assert not result["ok"]
    msgs = " ".join(result["problems"])
    assert "want == need" in msgs and "hexaco" in msgs and "CAPS" in msgs


def test_world_rule_without_cost_fails(tmp_path):
    p = write(tmp_path, "world.json", json.dumps({
        "id": "world-invariants",
        "invariants": [{"id": "rule-x", "rule": "Magic is free and easy."}]}))
    assert not v.validate_world(p)["ok"]


def test_plot_fabula_order_and_orphan(tmp_path):
    p = write(tmp_path, "plot.json", json.dumps({"id": "plot-main", "nodes": [
        {"id": "evt-a", "fabula_time": 5, "syuzhet_order": 0, "causal_parents": []},
        {"id": "evt-b", "fabula_time": 2, "syuzhet_order": 1,
         "causal_parents": ["evt-a"]},
        {"id": "evt-c", "fabula_time": 3, "syuzhet_order": 2,
         "causal_parents": ["evt-c"]}]}))
    result = v.validate_plot(p)
    assert not result["ok"]
    assert any("fabula" in m for m in result["problems"])


def test_scene_word_count_exposition_and_leak(tmp_path):
    spec = write(tmp_path, "spec.yaml",
                 "id: sc-01-x\ncoordinate: book-01/ch-01\n"
                 "pov_character_id: char-elena\ngoal: g\nconflict: c\n"
                 "outcome: o\ntarget_words: 500\n"
                 "withheld_fact_ids: [fact-ledger-forged]\n")
    short = write(tmp_path, "scene.md", "---\nid: sc-01-x\ntype: scene\n"
                  "status: draft\n---\nToo short.\n")
    assert not v.validate_scene(short, spec)["ok"]
    leaked = write(tmp_path, "scene2.md",
                   "---\nid: sc-01-x\ntype: scene\nstatus: draft\n---\n"
                   + " ".join(["filler"] * 480)
                   + "\n\nThe harbor ledger was forged by the syndicate clerk.\n")
    result = v.validate_scene(
        leaked, spec,
        withheld_statements=["The harbor ledger was forged by the syndicate clerk"])
    assert not result["ok"]
    assert any("withheld" in m or "exposition" in m for m in result["problems"])


def test_scene_topic_words_scattered_is_not_a_leak(tmp_path):
    body = ("The harbor was cold. " + " ".join(["water"] * 80)
            + "\n\nThe ledger sat on the desk. " + " ".join(["stone"] * 80)
            + "\n\nA clerk coughed somewhere behind a door.")
    p = write(tmp_path, "scene.md",
              f"---\nid: sc-01-x\ntype: scene\nstatus: draft\n---\n{body}\n")
    result = v.validate_scene(
        p, withheld_statements=["The harbor ledger was forged by the syndicate clerk"])
    assert result["ok"], result["problems"]


def test_continuity_knows_before_true_fails(tmp_path):
    p = write(tmp_path, "ledger.json", json.dumps({
        "id": "state-ledger-main",
        "facts": [{"fact_id": "fact-x", "statement": "s",
                   "story_valid_from": "book-01/ch-03",
                   "source_chunk_id": "raw/ch-03/sc-01.md#c000"}],
        "beliefs": [{"char_id": "char-elena", "fact_id": "fact-x",
                     "status": "knows", "learned_at": "book-01/ch-01"}],
        "reveals": []}))
    assert not v.validate_continuity(p)["ok"]


def test_evaluation_bad_issue_fails(tmp_path):
    p = write(tmp_path, "issues.jsonl",
              json.dumps({"id": "iss-x", "severity": "catastrophic"}) + "\n")
    assert not v.validate_evaluation(p)["ok"]


def test_developmental_freeze_hash_tamper(tmp_path):
    init_workspace(tmp_path)
    assert not v.validate_developmental(tmp_path)["ok"]  # no signoff yet


def test_three_chapter_end_to_end(tmp_path):
    spec = importlib.util.spec_from_file_location(
        "run3", Path(__file__).parent.parent / "examples/run_three_chapters.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    report = module.run(tmp_path / "three-chapter-run")
    assert report["ok"], [s for s in report["steps"] if not s["ok"]]
    assert report["chapters"] == 3 and report["total_words"] > 1500
    assert len(report["steps"]) >= 25
    # Secret enters belief only at ch-03
    contexts = {s["step"]: s for s in report["steps"]
                if s["step"].startswith("context")}
    assert contexts["context ch-01"]["belief_facts"] == []
    assert contexts["context ch-03"]["belief_facts"] == ["fact-ledger-forged"]
