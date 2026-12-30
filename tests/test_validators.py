"""Deep validator tests: each gate must pass good input and fail bad."""
import importlib.util
import json
from pathlib import Path

from plotloom import validators as v
from plotloom.scaffold import init_workspace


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


def test_scene_rejects_echoed_skill_instructions(tmp_path):
    echo = write(tmp_path, "echo.md",
                 "## When to use\n\nScene spec queued in .harness/scene_queue.json.\n"
                 "\n## Inputs\n\n- scene-spec YAML\n\n## Procedure\n\n1. Hydrate context.\n")
    assert "writer result contains Plotloom skill instructions" in v.validate_scene(echo)["problems"]
    scene = write(tmp_path, "scene.md",
                  "## Procedure\n\nSef rubbed his thumb over the word until the ink came off.\n")
    assert v.validate_scene(scene)["ok"]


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
        {"id": "evt-a", "kind": "baseline", "fabula_time": 5,
         "syuzhet_order": 0, "causal_parents": []},
        {"id": "evt-b", "kind": "inciting", "fabula_time": 2,
         "syuzhet_order": 1, "causal_parents": ["evt-a"]},
        {"id": "evt-c", "kind": "escalation", "fabula_time": 3,
         "syuzhet_order": 2, "causal_parents": ["evt-c"]}]}))
    result = v.validate_plot(p)
    assert not result["ok"]
    assert any("fabula" in m for m in result["problems"])


def test_plot_opening_contract(tmp_path):
    inciting_first = write(tmp_path, "inciting-first.json", json.dumps({
        "id": "plot-main", "nodes": [
            {"id": "evt-inc", "kind": "inciting", "fabula_time": 1,
             "syuzhet_order": 0, "causal_parents": []},
            {"id": "evt-esc", "kind": "escalation", "fabula_time": 2,
             "syuzhet_order": 1, "causal_parents": ["evt-inc"]}]}))
    bad = v.validate_plot(inciting_first)
    assert not bad["ok"]
    assert any("grounding" in m.lower() for m in bad["problems"])

    other_before_inciting = write(tmp_path, "other-first.json", json.dumps({
        "id": "plot-main", "nodes": [
            {"id": "evt-pre", "kind": "other", "fabula_time": 0,
             "syuzhet_order": 0, "causal_parents": []},
            {"id": "evt-inc", "kind": "inciting", "fabula_time": 1,
             "syuzhet_order": 1, "causal_parents": ["evt-pre"]}]}))
    bad_other = v.validate_plot(other_before_inciting)
    assert not bad_other["ok"]
    assert any("baseline/attachment" in m for m in bad_other["problems"])

    bad_kind = write(tmp_path, "bad-kind.json", json.dumps({
        "id": "plot-main", "nodes": [
            {"id": "evt-base", "kind": "baseline", "fabula_time": 0,
             "syuzhet_order": 0, "causal_parents": []},
            {"id": "evt-rev", "kind": "revelation", "fabula_time": 1,
             "syuzhet_order": 1, "causal_parents": ["evt-base"]}]}))
    assert not v.validate_plot(bad_kind)["ok"]

    missing_kind = write(tmp_path, "missing-kind.json", json.dumps({
        "id": "plot-main", "nodes": [
            {"id": "evt-base", "fabula_time": 0,
             "syuzhet_order": 0, "causal_parents": []}]}))
    assert not v.validate_plot(missing_kind)["ok"]

    with_baseline = write(tmp_path, "with-baseline.json", json.dumps({
        "id": "plot-main", "nodes": [
            {"id": "evt-base", "kind": "baseline", "fabula_time": 0,
             "syuzhet_order": 0, "causal_parents": []},
            {"id": "evt-inc", "kind": "inciting", "fabula_time": 1,
             "syuzhet_order": 1, "causal_parents": ["evt-base"]},
            {"id": "evt-esc", "kind": "escalation", "fabula_time": 2,
             "syuzhet_order": 2, "causal_parents": ["evt-inc"]}]}))
    assert v.validate_plot(with_baseline)["ok"]

    with_waiver = write(tmp_path, "with-waiver.json", json.dumps({
        "id": "plot-main",
        "opening_waiver": {"approved_by": "author", "reason": "Cold open thriller"},
        "nodes": [
            {"id": "evt-inc", "kind": "inciting", "fabula_time": 1,
             "syuzhet_order": 0, "causal_parents": []},
            {"id": "evt-esc", "kind": "escalation", "fabula_time": 2,
             "syuzhet_order": 1, "causal_parents": ["evt-inc"]}]}))
    assert v.validate_plot(with_waiver)["ok"]

    invalid_waiver = write(tmp_path, "invalid-waiver.json", json.dumps({
        "id": "plot-main",
        "opening_waiver": {"approved_by": "author", "reason": ""},
        "nodes": [
            {"id": "evt-inc", "kind": "inciting", "fabula_time": 1,
             "syuzhet_order": 0, "causal_parents": []}]}))
    assert not v.validate_plot(invalid_waiver)["ok"]


def test_scene_word_count_exposition_and_leak(tmp_path):
    spec = write(tmp_path, "spec.yaml",
                 "id: sc-01-x\ncoordinate: book-01/ch-01\n"
                 "pov_character_id: char-elena\nbeat_type: other\n"
                 "goal: g\nconflict: c\n"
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
    assert any("withheld" in m for m in result["problems"])


def test_scene_topic_words_scattered_is_not_a_leak(tmp_path):
    body = ("The harbor was cold. " + " ".join(["water"] * 80)
            + "\n\nThe ledger sat on the desk. " + " ".join(["stone"] * 80)
            + "\n\nA clerk coughed somewhere behind a door.")
    p = write(tmp_path, "scene.md",
              f"---\nid: sc-01-x\ntype: scene\nstatus: draft\n---\n{body}\n")
    result = v.validate_scene(
        p, withheld_statements=["The harbor ledger was forged by the syndicate clerk"])
    assert result["ok"], result["problems"]


def test_scene_opening_beat_type_contract(tmp_path):
    prose = (
        "Elena brewed coffee and sorted the morning mail while her brother "
        "repaired the hinge on the pantry door.\n\n"
        '"Hold this flat," Tomas said, tapping the brass pin home.\n\n'
        "She braced the oak frame and smiled at the kettle whistling behind him."
    )
    scene = write(tmp_path, "scene.md",
                  f"---\nid: sc-01-open\ntype: scene\nstatus: draft\n---\n{prose}\n")

    bad_spec = write(tmp_path, "bad-spec.yaml",
                     "id: sc-01-open\ncoordinate: book-01/ch-01/sc-01\n"
                     "pov_character_id: char-elena\nbeat_type: inciting\n"
                     "goal: g\nconflict: c\noutcome: o\n")
    bad = v.validate_scene(scene, bad_spec)
    assert not bad["ok"]
    assert any("grounding" in m.lower() for m in bad["problems"])

    bad_slug_spec = write(tmp_path, "bad-slug-spec.yaml",
                          "id: sc-01-open\ncoordinate: book-02/ch-01/sc-01-arrival\n"
                          "pov_character_id: char-elena\nbeat_type: climax\n"
                          "goal: g\nconflict: c\noutcome: o\n")
    assert not v.validate_scene(scene, bad_slug_spec)["ok"]

    waived_spec = write(tmp_path, "waived-spec.yaml",
                        "id: sc-01-open\ncoordinate: book-01/ch-01/sc-01\n"
                        "pov_character_id: char-elena\nbeat_type: inciting\n"
                        "opening_waiver:\n  approved_by: author\n"
                        "  reason: Cold open chosen by author\n"
                        "goal: g\nconflict: c\noutcome: o\n")
    assert v.validate_scene(scene, waived_spec)["ok"]

    base_spec = write(tmp_path, "base-spec.yaml",
                      "id: sc-01-open\ncoordinate: book-01/ch-01/sc-01\n"
                      "pov_character_id: char-elena\nbeat_type: baseline\n"
                      "goal: g\nconflict: c\noutcome: o\n")
    assert v.validate_scene(scene, base_spec)["ok"]

    sc02_spec = write(tmp_path, "sc02-spec.yaml",
                      "id: sc-02-inc\ncoordinate: book-01/ch-01/sc-02\n"
                      "pov_character_id: char-elena\nbeat_type: inciting\n"
                      "goal: g\nconflict: c\noutcome: o\n")
    assert v.validate_scene(scene, sc02_spec)["ok"]


def test_hooks_opening_and_serial_contract(tmp_path):
    flat_ending = write(tmp_path, "ch01.md",
                        "---\nid: sc-01-ch\ntype: scene\nstatus: draft\n---\n"
                        "Morning came quietly to the harbor office.\n\n"
                        "Elena finished her tea and wiped the desk clean.\n")
    # The checker handles the structural opening contract.
    base_spec = write(tmp_path, "base.yaml",
                      "id: sc-01-ch\ncoordinate: book-01/ch-01/sc-01\n"
                      "pov_character_id: char-elena\nbeat_type: baseline\n"
                      "goal: g\nconflict: c\noutcome: o\n")
    ok_res = v.validate_hooks(flat_ending, base_spec)
    assert ok_res["ok"]

    # Chapter-1 opening inciting without waiver is a problem, not a warning.
    inc_spec = write(tmp_path, "inc.yaml",
                     "id: sc-01-ch\ncoordinate: book-01/ch-01/sc-01\n"
                     "pov_character_id: char-elena\nbeat_type: inciting\n"
                     "goal: g\nconflict: c\noutcome: o\n")
    inc_res = v.VALIDATORS["SKL-016"](tmp_path, flat_ending, {"spec": inc_spec})
    assert not inc_res["ok"]
    assert any("grounding" in m.lower() for m in inc_res["problems"])

    # Serial mode calls for editorial review regardless of ending keywords.
    serial_spec = write(tmp_path, "serial.yaml",
                        "id: sc-01-ch\ncoordinate: book-01/ch-01/sc-01\n"
                        "pov_character_id: char-elena\nbeat_type: baseline\n"
                        "craft_flags:\n  serial: true\n"
                        "goal: g\nconflict: c\noutcome: o\n")
    for ending in ("She closed the door.", "For a year I went down to meet it."):
        chapter = write(tmp_path, "serial.md", ending)
        result = v.validate_hooks(chapter, serial_spec)
        assert result["ok"]
        assert any("Review the serial ending" in msg for msg in result["warnings"])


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


def test_flash_story_can_close_a_serial(tmp_path):
    premise = write(tmp_path, "premise.json", json.dumps({
        "id": "premise-main", "logline": "A baker rescues the morning trade with borrowed frying pans.",
        "genre": "comedy", "protagonist_id": "char-nell",
        "central_conflict": "The ovens are cold.", "target_words": 20}))
    assert v.validate_premise(premise)["ok"]
    spec = write(tmp_path, "spec.yaml",
                 "id: sc-01-bread\ncoordinate: book-01/ch-01/sc-01\n"
                 "pov_character_id: char-nell\nbeat_type: baseline\n"
                 "goal: bake\nconflict: no heat\noutcome: sells griddle bread\n"
                 "target_words: 20\nstory_end: true\ncraft_flags:\n  serial: true\n")
    scene = write(tmp_path, "bakery.md",
                  "Nell sent the apprentices home for frying pans. "
                  "By noon there was a queue down the lane for griddle bread.")
    assert v.validate_scene(scene, spec)["ok"]
    result = v.validate_hooks(scene, spec)
    assert result["ok"]
    assert any("final impression" in w for w in result["warnings"])
    assert not any("read on" in w for w in result["warnings"])
    spec.write_text(spec.read_text().replace("story_end: true", "story_end: 'false'"))
    assert not v.validate_hooks(scene, spec)["ok"]


def test_style_signals_are_advisory(tmp_path):
    scene = write(tmp_path, "paragraph.md", "She counted to a hundred. " * 33)
    result = v.validate_scene(scene)
    assert result["ok"] and result["warnings"]
    exchange = write(tmp_path, "exchange.md", '"Afraid?"\n\n"Afraid. Afraid. Afraid."')
    for check in (v.validate_dialogue, v.validate_emotion):
        result = check(exchange)
        assert result["ok"] and result["warnings"]


def test_emotion_review_allows_plain_admission_and_counts_whole_words(tmp_path):
    scene = write(tmp_path, "admission.md",
                  "I was sad, angry, afraid and nervous. The train left the station.")
    result = v.validate_emotion(scene)
    assert result["ok"] and not result["warnings"]
    assert result["metrics"]["sensory_anchors"] == 0
    assert result["metrics"]["emotion_labels"] == 4
    repeated = write(tmp_path, "refrain.md", "Cold. Cold. Cold. Cold.")
    result = v.validate_emotion(repeated)
    assert result["ok"] and any("cold" in w for w in result["warnings"])
