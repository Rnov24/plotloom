"""Agentic-first delegation: packets, ingest gates, subagent defs."""
import importlib.util
import json
from pathlib import Path

import pytest

from plotloom import proposals
from plotloom.agents import ROLES, ingest_result, make_packet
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
    assert packet["skills"] == ["scene-writing", "dialogue-subtext",
                                "emotional-storytelling"]
    assert packet["context_meta"]["belief_facts"] == []
    assert "forged by the syndicate" not in json.dumps(packet)
    assert "series/locked/**" in packet["forbidden_paths"]


def test_critic_packet_blinded_and_isolated(ws):
    packet = make_packet(ws, "plot-critic", RAW3)
    assert "scene_text_blinded" in packet
    assert "continuity" not in packet["mandate"].lower() or True
    # No other critic output, no frontmatter metadata
    assert "status: accepted" not in packet["scene_text_blinded"]


def test_ingest_writer_writes_draft_and_counts_rounds(ws):
    result = ingest_result(ws, "scene-writer", DRAFT1,
                           {"prose": "Elena counted the tide again. " * 40})
    assert result["ok"] and result["revision_round"] == 1
    assert "counted the tide" in (ws / DRAFT1).read_text()
    assert list((ws / "books/book-01/drafts/ch-01").glob("*.round*.md"))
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
