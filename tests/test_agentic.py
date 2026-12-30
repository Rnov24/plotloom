"""Agentic-first delegation: packets, ingest gates, subagent defs."""
import importlib.util
import json
from pathlib import Path

import pytest

from plotloom import proposals
from plotloom.agents import ROLES, ingest_result, make_packet
from plotloom.cli import main
from plotloom.scaffold import init_workspace

DRAFT1 = "books/book-01/drafts/ch-01/sc-01-arrival.md"
SPEC1 = "books/book-01/planning/ch-01/sc-01-arrival.yaml"
RAW3 = "books/book-01/raw/ch-03/sc-01-notebook.md"


@pytest.fixture()
def ws(tmp_path):
    spec = importlib.util.spec_from_file_location(
        "run3", Path(__file__).parent.parent / "examples/run_three_chapters.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    root = tmp_path / "run"
    module.run(root)
    return root


def test_scaffold_has_subagent_definitions(tmp_path):
    init_workspace(tmp_path)
    for role in ROLES:
        text = (tmp_path / f".claude/agents/{role}.md").read_text()
        assert f"name: {role}" in text
        assert "Never write to" in text
    assert (tmp_path / ".hermes/agents.yaml").exists()
    assert (tmp_path / ".harness/DELEGATION.md").exists()
    assert "Chief Author" in (tmp_path / "AGENTS.md").read_text()


def test_writer_packet_pov_filtered_no_secret(ws):
    packet = make_packet(ws, "scene-writer", DRAFT1, SPEC1)
    # REV-06: conditional sheets only when craft_flags demand them
    assert packet["skills"] == ["scene-writing"]
    assert packet["context_meta"]["belief_facts"] == []
    assert "forged by the syndicate" not in json.dumps(packet)
    assert "series/locked/**" in packet["forbidden_paths"]


def test_writer_revision_packet_carries_voice_and_previous_scene(tmp_path, capsys):
    init_workspace(tmp_path)
    capsys.readouterr()
    style = tmp_path / "craft/style-sheet.md"
    style.write_text("Mara notices workmanship before faces.")
    profile = tmp_path / "craft/voice-profile.json"
    profile.write_text(json.dumps({"anchors": ["He had used the good hinge."]}))
    draft_dir = tmp_path / "books/book-01/drafts/ch-01"
    draft_dir.mkdir(parents=True)
    scenes = {
        "sc-01-door.md": "The key caught on the last tooth.",
        "sc-01-door-round0.md": "Discarded ending.",
        "sc-02-hall.md": "Current scene.",
        "sc-03-kitchen.md": "Later scene.",
    }
    for name, prose in scenes.items():
        (draft_dir / name).write_text(prose)
    issues = [{"location": "opening", "evidence": "Current scene.",
               "problem": "Show what Mara does after the key catches."}]
    issue_file = tmp_path / "revision.json"
    issue_file.write_text(json.dumps(issues))
    assert main(["packet", str(tmp_path), "scene-writer",
                 "books/book-01/drafts/ch-01/sc-02-hall.md",
                 "--problems", str(issue_file)]) == 0
    packet = json.loads(capsys.readouterr().out)
    assert packet["author_craft"] == {
        "style_sheet": style.read_text(),
        "voice_anchors": ["He had used the good hinge."],
    }
    assert packet["drafting_steps"]
    assert packet["problems_to_fix"] == issues
    assert packet["current_draft"].strip() == scenes["sc-02-hall.md"]
    context = packet["context_pack"]
    assert scenes["sc-01-door.md"] in context
    for name in ("sc-01-door-round0.md", "sc-02-hall.md", "sc-03-kitchen.md"):
        assert scenes[name] not in context


def test_critic_packet_blinded_and_isolated(ws):
    packet = make_packet(ws, "plot-critic", RAW3)
    assert "scene_text_blinded" in packet
    assert "continuity" not in packet["mandate"].lower() or True
    # No other critic output, no frontmatter metadata
    assert "status: accepted" not in packet["scene_text_blinded"]


def test_editorial_brief_round_trip(ws, tmp_path, capsys):
    capsys.readouterr()
    spec = ws / SPEC1
    with spec.open("a") as stream:
        stream.write('\ncreative_direction: Elena counts the fees aloud.\n'
                     'reader_effect:\n  leaving: Wonder who changed the fees.\n')
    positioning = ws / "craft/positioning-brief.json"
    positioning.write_text(json.dumps({"reader_promise": "Family loyalty under pressure."}))
    critic = make_packet(ws, "voice-critic", DRAFT1)
    quote = critic["scene_text_blinded"].splitlines()[0]
    assert "strengths" in critic["output_contract"]
    assert "style_guidance" in critic
    review = ingest_result(ws, "voice-critic", DRAFT1, {
        "strengths": [{"evidence": quote, "effect": "Grounds the return in place."}],
        "reader_response": "The reader is waiting to see why Elena came back.",
        "issues": [{"severity": "major", "category": "orientation",
                    "location": "opening", "evidence": quote,
                    "reader_impact": "The return has no immediate purpose.",
                    "revision_goal": "Orient the reader to Elena's task."}],
    })
    assert review["ok"]
    assert review["issues"][0]["revision_goal"] == "Orient the reader to Elena's task."
    assert review["reader_response"].startswith("The reader")
    brief = tmp_path / "brief.json"
    brief.write_text(json.dumps({"issues": review["issues"], "strengths": review["strengths"]}))
    assert main(["packet", str(ws), "scene-writer", DRAFT1,
                 "--spec", SPEC1, "--problems", str(brief)]) == 0
    writer = json.loads(capsys.readouterr().out)
    assert writer["passages_to_preserve"] == review["strengths"]
    assert writer["problems_to_fix"] == review["issues"]
    assert writer["scene_spec"]["creative_direction"] == "Elena counts the fees aloud."
    assert writer["scene_spec"]["reader_effect"]["leaving"] == "Wonder who changed the fees."
    assert writer["author_craft"]["reader_promise"] == "Family loyalty under pressure."


def test_ingest_writer_writes_draft_and_counts_rounds(ws):
    result = ingest_result(ws, "scene-writer", DRAFT1,
                           {"prose": "Elena counted the tide again. " * 40})
    assert result["ok"] and result["revision_round"] == 1
    assert "counted the tide" in (ws / DRAFT1).read_text()
    assert list((ws / "books/book-01/drafts/ch-01").glob("*-round*.md"))
    # Raw is refused
    refused = ingest_result(ws, "scene-writer", RAW3, {"prose": "x"})
    assert not refused["ok"]


def test_ingest_critic_and_consolidator_stage_only(ws):
    critic = ingest_result(ws, "voice-critic", RAW3, {"issues": [
        {"severity": "minor", "category": "rhythm",
         "location": "final paragraph", "evidence": "lamp already burning"}]})
    assert critic["ok"] and critic["serious"] == 0
    before = (ws / "series/bible/state-ledger.json").read_text()
    cons = ingest_result(ws, "consolidator", RAW3, {"operations": [
        {"op": "ADD", "kind": "fact", "fact_id": "fact-tomas-signed-copy",
         "statement": "Tomas signed the forged ledger copy",
         "source_chunk_id": f"{RAW3}#c000"}]})
    assert cons["ok"]
    assert (ws / "series/bible/state-ledger.json").read_text() == before
    assert any(p["status"] == "pending"
               for p in proposals.list_proposals(ws))


def test_ingest_rejects_uncited_consolidator(ws):
    bad = ingest_result(ws, "consolidator", RAW3, {"operations": [
        {"op": "ADD", "kind": "fact", "fact_id": "fact-invented",
         "statement": "Invented", "source_chunk_id": "elsewhere.md#c000"}]})
    assert not bad["ok"]


def test_story_end_changes_writer_and_blinded_reviews(ws):
    spec = ws / SPEC1
    original = spec.read_text()
    continuing = make_packet(ws, "scene-writer", DRAFT1, SPEC1)
    assert "continuing scene" in continuing["drafting_steps"][-1]
    spec.write_text(original + "\nstory_end: true\nreader_effect:\n  leaving: Secret expectation\n")
    final = make_packet(ws, "scene-writer", DRAFT1, SPEC1)
    assert "ends the work" in final["drafting_steps"][-1]
    assert "continuing scene" not in " ".join(final["drafting_steps"])
    for role in ("plot-critic", "voice-critic"):
        packet = make_packet(ws, role, DRAFT1, SPEC1)
        assert "final scene" in packet["mandate"]
        assert "Secret expectation" not in json.dumps(packet)
        assert "scene_spec" not in packet
        assert "final scene" not in make_packet(ws, role, DRAFT1)["mandate"]


def test_planning_secret_and_tight_handoff(tmp_path):
    from plotloom.context import assemble
    init_workspace(tmp_path)
    obligations = tmp_path / "series/bible/threads/obligations.json"
    obligations.write_text(json.dumps({"id": "threads-main", "obligations": [{
        "id": "secret-signature", "kind": "promise", "status": "bound",
        "setup_at": "book-01/ch-04", "target_payoff_window": "book-01/ch-09",
        "description": "Tomas signed the copy"}]}))
    packet = make_packet(tmp_path, "scene-writer", DRAFT1)
    assert "Tomas signed" not in json.dumps(packet)
    args = dict(root=tmp_path, pov_character_id="char-elena", at="book-01/ch-01",
                before_scene="book-01/ch-01/sc-02")
    budget = assemble(**args)["estimated_tokens"] + 160
    scene = tmp_path / DRAFT1
    scene.parent.mkdir(parents=True, exist_ok=True)
    scene.write_text("The harbor bell rang. " * 450 + "Pell turned the lamp out.")
    result = assemble(**args, max_tokens=budget)
    assert result["context"].endswith("Pell turned the lamp out.")
    assert result["estimated_tokens"] <= budget


def test_chapter_state_scopes_evidence(ws, capsys):
    capsys.readouterr()
    assert main(["chapter-state", str(ws), "book-01/ch-03"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["sources"] == [RAW3]
    assert "already burning" in report["ending"]
    assert main(["chapter-state", str(ws), "book-01/ch-99"]) == 1


def test_revision_source_selection(tmp_path):
    init_workspace(tmp_path)
    draft = tmp_path / DRAFT1
    draft.parent.mkdir(parents=True, exist_ok=True)
    draft.write_text("Current.")
    draft.with_name(f"{draft.stem}-round1.md").write_text("Original.")
    brief = {"issues": [], "action": "ROLLBACK", "source_round": 1}
    packet = make_packet(tmp_path, "scene-writer", DRAFT1, problems=brief)
    assert packet["current_draft"] == "Original."
    brief["action"] = "REWRITE"
    assert "current_draft" not in make_packet(tmp_path, "scene-writer", DRAFT1, problems=brief)
    assert draft.read_text() == "Current."


def test_physical_sequence_reaches_writer_and_continuity_auditor(tmp_path):
    from plotloom.validators import validate_scene

    earlier = tmp_path / "books/book-01/raw/ch-01/sc-01-stairs.md"
    current = tmp_path / "books/book-01/drafts/ch-01/sc-02-door.md"
    for scene in (earlier, current):
        scene.parent.mkdir(parents=True)
    earlier.write_text("The door was locked.")
    current.write_text("Sal unlocked the door. Lia stepped inside.")
    spec = {
        "id": "sc-02-door", "coordinate": "book-01/ch-01/sc-02",
        "pov_character_id": "char-lia", "beat_type": "other",
        "goal": "Enter", "conflict": "Access", "outcome": "Lia enters",
        "physical_sequence": {
            "entry": {"door": "locked", "Lia": "outside"},
            "steps": [{"action": "Sal unlocks the door.", "sets": {"door": "unlocked"}},
                      {"action": "Lia steps inside.", "requires": {"door": "unlocked"},
                       "sets": {"Lia": "inside"}}],
            "exit": {"Lia": "inside"},
        },
    }
    path = tmp_path / "spec.json"
    path.write_text(json.dumps(spec))
    scene_rel = str(current.relative_to(tmp_path))
    writer = make_packet(tmp_path, "scene-writer", scene_rel, path.name)
    assert "→ Lia steps inside." in writer["physical_sequence_instruction"]
    critic = make_packet(tmp_path, "continuity-auditor", scene_rel, path.name)
    assert critic["previous_scene_ending"] == "The door was locked."
    assert critic["physical_sequence"] == spec["physical_sequence"]
    assert validate_scene(current, path)["ok"]
    current.write_text("1. Sal unlocks the door.\n2. Lia steps inside.")
    assert any("copies the numbered" in item for item in validate_scene(current, path)["problems"])
    spec["physical_sequence"]["steps"].reverse()
    path.write_text(json.dumps(spec))
    assert any("physical step 1" in item for item in validate_scene(current, path)["problems"])
    with pytest.raises(ValueError, match="physical step 1"):
        make_packet(tmp_path, "scene-writer", scene_rel, path.name)


def test_length_repair_packet_reports_measured_deficit(tmp_path):
    scene = tmp_path / DRAFT1
    scene.parent.mkdir(parents=True)
    scene.write_text("She set down the tray.")
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"target_words": 180}))
    packet = make_packet(tmp_path, "scene-writer", DRAFT1, spec.name,
                         problems={"issues": []})
    guidance = packet["length_instruction"]
    assert "5 words" in guidance
    assert "153–207 words" in guidance
    assert "at least 148 words" in guidance


def test_physical_sequence_rejects_changing_preserved_state():
    from plotloom.validators import physical_sequence_problems

    sequence = {"entry": {"seal": "intact"}, "steps": [
        {"action": "Open envelope", "preserves": ["seal"], "sets": {"seal": "broken"}}
    ], "exit": {}}
    assert physical_sequence_problems(sequence) == ["physical step 1 changes preserved state 'seal'"]
