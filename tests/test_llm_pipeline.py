"""Consolidator / critic / revision tests with a fake LLM transport.

The fake model returns canned JSON; what is verified is the
deterministic validation, HITL staging, blinding, zero-diff, and
the max_revisions circuit breaker around it.
"""
import importlib.util
import json
from pathlib import Path

import pytest

from plotloom import proposals
from plotloom.consolidator import consolidate_scene
from plotloom.critic import critique_scene
from plotloom.llm import LLMClient, LLMNotConfigured
from plotloom.revision import queue_entry, revise_scene


def fake_client(responses):
    """responses: list of dicts, or callable(payload)->dict."""
    calls = []

    def transport(payload):
        calls.append(payload)
        out = responses(payload) if callable(responses) else responses.pop(0)
        content = out if isinstance(out, str) else json.dumps(out)
        return {"choices": [{"message": {"content": content}}]}

    client = LLMClient(transport=transport)
    client.calls = calls
    return client


@pytest.fixture()
def ws(tmp_path):
    spec = importlib.util.spec_from_file_location(
        "run3", Path(__file__).parent.parent / "examples/run_three_chapters.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    root = tmp_path / "run"
    module.run(root)
    return root


SCENE3 = "books/book-01/raw/ch-03/sc-01-notebook.md"


def test_no_llm_configured_refuses(monkeypatch):
    for var in ("PLOTLOOM_LLM_BASE_URL", "PLOTLOOM_LLM_API_KEY",
                "PLOTLOOM_LLM_MODEL"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(LLMNotConfigured):
        LLMClient().chat("critic", "s", "u")


def test_consolidator_stages_proposal_never_mutates_canon(ws):
    before = (ws / "series/bible/state-ledger.json").read_text()
    client = fake_client([{"operations": [
        {"op": "ADD", "kind": "fact", "fact_id": "fact-tomas-signed-copy",
         "statement": "Tomas signed the forged ledger copy",
         "source_chunk_id": f"{SCENE3}#c000"},
        {"op": "ADD", "kind": "belief", "fact_id": "fact-tomas-signed-copy",
         "char_id": "char-elena", "status": "knows",
         "learned_at": "book-01/ch-03", "source_chunk_id": f"{SCENE3}#c000"},
    ]}])
    result = consolidate_scene(ws, SCENE3, client)
    assert result["ok"], result
    # Canon untouched until human approval
    assert (ws / "series/bible/state-ledger.json").read_text() == before
    pending = [p for p in proposals.list_proposals(ws)
               if p["status"] == "pending"]
    assert any(p["kind"] == "canon_promotion" for p in pending)
    # Human approves -> ledger gains the fact
    prop = [p for p in pending if p["kind"] == "canon_promotion"][0]
    assert proposals.decide(ws, prop["id"], approve=True)["ok"]
    ledger = json.loads((ws / "series/bible/state-ledger.json").read_text())
    assert any(f["fact_id"] == "fact-tomas-signed-copy" for f in ledger["facts"])


def test_consolidator_rejects_uncited_and_future_knowledge(ws):
    client = fake_client([{"operations": [
        {"op": "ADD", "kind": "belief", "fact_id": "fact-ledger-forged",
         "char_id": "char-elena", "status": "knows",
         "learned_at": "book-01/ch-09",
         "source_chunk_id": "somewhere/else.md#c000"},
    ]}])
    result = consolidate_scene(ws, SCENE3, client)
    assert not result["ok"]
    msgs = " ".join(result["problems"])
    assert "citation" in msgs and "future knowledge" in msgs


def test_consolidator_rejects_contradicting_add(ws):
    client = fake_client([{"operations": [
        {"op": "ADD", "kind": "fact", "fact_id": "fact-ledger-forged",
         "statement": "The ledger was perfectly genuine",
         "source_chunk_id": f"{SCENE3}#c000"},
    ]}])
    result = consolidate_scene(ws, SCENE3, client)
    assert not result["ok"]
    assert any("contradicts" in p for p in result["problems"])


def test_critic_blinded_isolated_zero_diff(ws):
    scene = ws / SCENE3
    before = scene.read_bytes()
    seen_systems = []

    def respond(payload):
        seen_systems.append(payload["messages"][0]["content"])
        assert "author:" not in payload["messages"][1]["content"].lower()
        return {"issues": [{"severity": "minor", "category": "pacing",
                            "location": "final paragraph",
                            "evidence": "lamp already burning"}]}

    client = fake_client(respond)
    result = critique_scene(ws, SCENE3, client=client)
    assert result["ok"] and len(result["issues"]) == 1  # deduped across critics
    assert len(seen_systems) == 3
    assert len(set(seen_systems)) == 3  # isolated, different mandates
    assert scene.read_bytes() == before  # zero-diff
    tracker = (ws / ".harness/editorial_issues.jsonl").read_text()
    assert "iss-plot-001" in tracker


def test_revision_loop_halts_at_max_revisions(ws):
    draft_rel = "books/book-01/drafts/ch-01/sc-01-arrival.md"
    # Critic always finds a major issue; writer returns same prose.
    def respond(payload):
        system = payload["messages"][0]["content"]
        if "scene writer" in system:
            assert "response_format" not in payload  # REV-01 dual-part
            return "Elena walked the quay. " * 60
        return {"issues": [{"severity": "major", "category": "causality",
                            "location": "opening", "evidence": "unclear goal"}]}

    client = fake_client(respond)
    result = revise_scene(ws, draft_rel,
                          "books/book-01/planning/ch-01/sc-01-arrival.yaml",
                          client)
    assert not result["ok"]
    assert result["action"] == "escalate_to_human"
    assert result["revision_round"] == 2
    assert queue_entry(ws, "book-01/ch-01")["status"] == "blocked"
    # Backups of both rounds kept
    assert list((ws / "books/book-01/drafts/ch-01").glob("*.round*.md"))


def test_revision_loop_passes_clean_scene(ws):
    draft_rel = "books/book-01/drafts/ch-01/sc-01-arrival.md"
    client = fake_client(lambda payload: {"issues": []})
    result = revise_scene(ws, draft_rel,
                          "books/book-01/planning/ch-01/sc-01-arrival.yaml",
                          client)
    assert result["ok"] and result["action"] == "awaiting_hitl"
    assert result["revision_round"] == 0
