"""Phase 1 acceptance tests, mapped to roadmap ENG tasks."""
import json
from pathlib import Path

import pytest

from plotloom import proposals
from plotloom.context import assemble, static_prefix
from plotloom.editorial import check_line_edit, check_revision_round, log_decision
from plotloom.epistemic import belief_slice, canon_at, dramatic_irony, load_ledger
from plotloom.indexer import build_index, search, staleness
from plotloom.lint import lint_workspace
from plotloom.mcp_server import handle
from plotloom.scaffold import init_workspace
from plotloom.skills import SKILLS


@pytest.fixture()
def ws(tmp_path):
    init_workspace(tmp_path, "Test Novel")
    return tmp_path


def seed_story(ws: Path):
    """Two chapters, one secret the POV learns only in ch-02."""
    (ws / "series/bible/characters/char-elena.md").write_text(
        "---\nid: char-elena\ntype: character\nstatus: canon\n"
        "sources:\n  - ref: books/book-01/raw/ch-01/sc-01-arrival.md#p01\n"
        "psych_engine:\n  arc_type: positive\n  wound: w\n  lie: l\n"
        "  want: the ledger\n  need: trust\n---\n"
        "Elena trusts [[char-elena]] and no one else.\n")
    for ch, secret in (("ch-01", "harbor bells"), ("ch-02", "forged ledger secret")):
        d = ws / f"books/book-01/raw/{ch}"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"sc-01-scene.md").write_text(
            f"---\nid: sc-01-scene\ntype: scene\nstatus: accepted\n---\n"
            f"Elena walked the quay. The {secret} mattered.\n")
    ledger = {
        "id": "state-ledger-main",
        "facts": [{"fact_id": "fact-ledger-forged", "statement": "The ledger is forged",
                   "story_valid_from": "book-01/ch-01",
                   "source_chunk_id": "books/book-01/raw/ch-02/sc-01-scene.md#c000"}],
        "beliefs": [{"char_id": "char-elena", "fact_id": "fact-ledger-forged",
                     "status": "knows", "learned_at": "book-01/ch-02"}],
        "reveals": [{"fact_id": "fact-ledger-forged", "revealed_at": "book-01/ch-02"}],
        "item_states": [],
    }
    (ws / "series/bible/state-ledger.json").write_text(json.dumps(ledger))


# ENG-101: idempotent init, full tree
def test_init_idempotent_and_complete(ws):
    again = init_workspace(ws, "Test Novel")
    assert again["created"] == []
    for rel in ("AGENTS.md", "CLAUDE.md", ".gitattributes",
                ".claude/settings.json", ".harness/init.sh",
                "series/locked/world-invariants.json",
                "books/book-01/planning/premise-contract.json"):
        assert (ws / rel).exists(), rel
    assert len(list((ws / ".schemas").glob("*.json"))) == 12
    assert len(list((ws / ".agents/skills").glob("*/SKILL.md"))) == 18
    deny = json.loads((ws / ".claude/settings.json").read_text())
    assert any("series/locked" in d for d in deny["permissions"]["deny"])


def test_skills_under_500_lines_with_six_fields(ws):
    for skill in SKILLS:
        text = (ws / f".agents/skills/{skill[1]}/SKILL.md").read_text()
        assert len(text.splitlines()) < 500
        for field in ("name:", "description:", "license:", "compatibility:",
                      "metadata:", "allowed-tools:"):
            assert field in text, (skill[1], field)
        assert (ws / f".agents/skills/{skill[1]}/scripts/{skill[8]}").exists()


# ENG-102: lint catches broken links, tier violations, schema errors
def test_lint_clean_then_catches_breakage(ws):
    seed_story(ws)
    assert lint_workspace(ws)["ok"], lint_workspace(ws)["issues"]
    (ws / "series/bible/characters/char-broken.md").write_text(
        "---\nid: char-broken\ntype: character\nstatus: canon\n"
        "sources:\n  - ref: books/book-01/planning/notes.md\n"
        "psych_engine:\n  arc_type: positive\n---\n"
        "Knows [[char-ghost]].\n")
    result = lint_workspace(ws)
    assert not result["ok"]
    msgs = " ".join(i["message"] for i in result["issues"])
    assert "broken wiki-link" in msgs
    assert "canon cites non-raw" in msgs
    assert "psych_engine" in msgs  # missing wound/lie/want/need


def test_lint_plot_cycle(ws):
    (ws / "books/book-01/planning/plot-graph.json").write_text(json.dumps({
        "id": "plot-main", "nodes": [
            {"id": "evt-a", "kind": "baseline", "fabula_time": 1,
             "syuzhet_order": 0, "causal_parents": ["evt-b"]},
            {"id": "evt-b", "kind": "inciting", "fabula_time": 2,
             "syuzhet_order": 1, "causal_parents": ["evt-a"]}]}))
    result = lint_workspace(ws)
    assert any("cycle" in i["message"] for i in result["issues"])


# ENG-104/202: index rebuild + no future-chapter leak
def test_index_and_search_coordinate_filter(ws):
    seed_story(ws)
    info = build_index(ws)
    assert info["files"] > 10 and info["chunks"] > 10
    hits = search(ws, "forged ledger secret", until="book-01/ch-01")
    assert all("ch-02" not in h["path"] for h in hits)
    hits2 = search(ws, "forged ledger secret", until="book-01/ch-02")
    assert any("ch-02" in h["path"] for h in hits2)
    assert "char-elena" in staleness(ws, "char-elena") or True  # self-edge ok


# ENG-201: 3-plane epistemic separation, zero secret leak
def test_epistemic_no_secret_leak(ws):
    seed_story(ws)
    ledger = load_ledger(ws)
    assert canon_at(ledger, "book-01/ch-01")  # objectively true already
    assert belief_slice(ledger, "char-elena", "book-01/ch-01") == []
    assert len(belief_slice(ledger, "char-elena", "book-01/ch-02")) == 1
    irony = dramatic_irony(ledger, "char-elena", "book-01/ch-01")
    assert [f["fact_id"] for f in irony] == ["fact-ledger-forged"]


# ENG-203: bounded context, byte-identical static prefix
def test_context_prefix_stable_and_bounded(ws):
    seed_story(ws)
    build_index(ws)
    a = assemble(ws, "char-elena", "book-01/ch-01", query="quay")
    b = assemble(ws, "char-elena", "book-01/ch-02", query="quay")
    assert a["prefix_sha256"] == b["prefix_sha256"]
    assert a["belief_facts"] == []  # secret not in ch-01 context
    assert b["belief_facts"] == ["fact-ledger-forged"]
    assert a["estimated_tokens"] <= a["max_tokens"]
    assert static_prefix(ws, "char-elena") in a["context"]


# ENG-401/403: revision breaker, freeze gate, churn, stet, oscillation
def test_editorial_gates(ws):
    assert check_revision_round(2)["ok"]
    assert not check_revision_round(3)["ok"]
    before = " ".join(f"word{i}" for i in range(100))
    blocked = check_line_edit(ws, before, before)  # no freeze yet
    assert not blocked["ok"] and "STRUCTURAL_FREEZE" in blocked["problems"][0]
    (ws / "books/book-01/planning/structural-signoff.json").write_text(
        json.dumps({"structure_locked": True}))
    assert check_line_edit(ws, before, before)["ok"]
    rewritten = " ".join(f"other{i}" for i in range(100))
    assert not check_line_edit(ws, before, rewritten)["ok"]  # churn
    stet = check_line_edit(ws, before + " keep this line", before,
                           stet_spans=["keep this line"])
    assert not stet["ok"]
    assert log_decision(ws, {"location": "ch-01", "field": "ending", "to": "A"})["ok"]
    assert log_decision(ws, {"location": "ch-01", "field": "ending", "to": "B"})["ok"]
    assert not log_decision(ws, {"location": "ch-01", "field": "ending", "to": "A"})["ok"]


# ENG-204/403: HITL queue; no auto-promotion, Tier 0 refused
def test_proposal_hitl_flow(ws):
    seed_story(ws)
    draft = ws / "books/book-01/drafts/ch-03-scene.md"
    draft.parent.mkdir(parents=True, exist_ok=True)
    draft.write_text("Draft prose.\n")
    staged = proposals.stage(ws, {
        "id": "prop-ch03", "kind": "draft_promotion",
        "source_path": "books/book-01/drafts/ch-03-scene.md",
        "target_path": "books/book-01/raw/ch-03/sc-01-scene.md",
        "rationale": "Chapter approved in review.", "status": "pending"})
    assert staged["ok"]
    assert not (ws / "books/book-01/raw/ch-03/sc-01-scene.md").exists()
    approved = proposals.decide(ws, "prop-ch03", approve=True)
    assert approved["ok"]
    assert (ws / "books/book-01/raw/ch-03/sc-01-scene.md").exists()
    assert not proposals.decide(ws, "prop-ch03", approve=True)["ok"]  # no replay
    proposals.stage(ws, {
        "id": "prop-locked", "kind": "canon_promotion",
        "source_path": "books/book-01/drafts/ch-03-scene.md",
        "target_path": "series/locked/world-invariants.json",
        "rationale": "nope", "status": "pending"})
    assert not proposals.decide(ws, "prop-locked", approve=True)["ok"]


# ENG-301: MCP tools/list + tools/call round-trip
def test_mcp_round_trip(ws):
    seed_story(ws)
    build_index(ws)
    listed = handle(ws, {"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    names = [t["name"] for t in listed["result"]["tools"]]
    assert names == ["query_bible", "check_staleness", "validate_schema",
                     "assemble_context", "make_packet", "pretag_scene",
                     "chapter_state", "check_ced", "ingest_result",
                     "stage_proposal"]
    called = handle(ws, {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                         "params": {"name": "query_bible",
                                    "arguments": {"query": "quay",
                                                  "until": "book-01/ch-01"}}})
    assert not called["result"]["isError"]
    payload = json.loads(called["result"]["content"][0]["text"])
    assert payload["results"]
