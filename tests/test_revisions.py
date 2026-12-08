"""REV-01..10 research-alignment verification tests."""
import importlib.util
import json
from pathlib import Path

import pytest

from plotloom import proposals
from plotloom.agents import ingest_result, make_packet
from plotloom.consolidator import _apply, slice_ledger_for_scene
from plotloom.context import assemble
from plotloom.editorial import structure_locked
from plotloom.llm import LLMClient
from plotloom.pipeline import status as pipeline_status
from plotloom.revision import revise_scene
from plotloom.scaffold import init_workspace, template_files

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


def test_dual_part_writer_no_json_wrapper(ws):
    seen = {}

    def transport(payload):
        seen.update(payload)
        return {"choices": [{"message": {"content": "Raw prose here."}}]}

    client = LLMClient(model="m", transport=transport)
    assert client.chat_text("writer", "s", "u") == "Raw prose here."
    assert "response_format" not in seen
    packet = make_packet(ws, "scene-writer", DRAFT1, SPEC1)
    assert "part0" in packet["output_contract"]
    result = ingest_result(ws, "scene-writer", DRAFT1,
                           "```markdown\nElena counted the tide. " * 1
                           + "word " * 100 + "\n```")
    assert result["ok"]
    assert "```" not in (ws / DRAFT1).read_text()


def test_line_editor_surgical_search_replace_and_gates(ws):
    # Full rewrite rejected
    bad = ingest_result(ws, "line-editor", DRAFT1, {"prose": "all new"})
    assert not bad["ok"]
    _, body = __import__("plotloom.frontmatter", fromlist=["x"]) \
        .read_markdown(ws / DRAFT1)
    anchor = body.split(".")[0] + "."
    before = (ws / DRAFT1).read_text()
    result = ingest_result(ws, "line-editor", DRAFT1, {
        "variants": [{"issue_id": "iss-1", "variant_id": "v1_tight",
                      "paragraph_index": 0, "search_anchor": anchor,
                      "replace_block": anchor.replace("Elena", "Elena Rostova"),
                      "rationale": "name anchor"}],
        "developmental_escalation": None})
    assert result["ok"], result
    assert (ws / DRAFT1).read_text() == before  # staged, not overwritten
    assert any(p["kind"] == "search_replace"
               for p in proposals.list_proposals(ws))
    # Ambiguous anchor rejected
    amb = ingest_result(ws, "line-editor", DRAFT1, {
        "variants": [{"variant_id": "v", "search_anchor": "the",
                      "replace_block": "a", "rationale": "x"}]})
    assert not amb["ok"]


def test_tier1_claude_deny_and_raw_only_citation(tmp_path):
    files = template_files()
    settings = json.loads(files[".claude/settings.json"])
    deny = settings["permissions"]["deny"]
    assert "Write(series/bible/**)" in deny
    assert "Edit(series/bible/**)" in deny
    assert "series/bible/" in files[".harness/hooks/pre-commit"]
    assert "PLOTLOOM_APPROVED_PROMOTION" in files[".harness/hooks/pre-commit"]
    init_workspace(tmp_path)
    bad = proposals.stage(tmp_path, {
        "id": "prop-bad", "kind": "canon_promotion",
        "source_path": "x.json", "target_path": "series/bible/y.json",
        "rationale": "r", "citations": [DRAFT1], "status": "pending"})
    assert not bad["ok"]
    good = proposals.stage(tmp_path, {
        "id": "prop-good", "kind": "canon_promotion",
        "source_path": "x.json", "target_path": "series/bible/y.json",
        "rationale": "r", "citations": [RAW3], "status": "pending"})
    assert good["ok"]


def test_bitemporal_update_preserves_history():
    ledger = {"facts": [{"fact_id": "fact-x", "statement": "old",
                         "story_valid_from": "book-01/ch-01",
                         "source_chunk_id": "a#c000"}],
              "beliefs": [], "reveals": [], "item_states": []}
    merged = _apply(ledger, [{
        "op": "UPDATE", "kind": "fact", "fact_id": "fact-x",
        "statement": "new", "transition_type": "retcon",
        "source_chunk_id": "b#c000"}], "book-01/ch-03")
    rows = [f for f in merged["facts"] if f["fact_id"] == "fact-x"]
    assert len(rows) == 2
    assert rows[0]["statement"] == "old"
    assert rows[0]["tx_recorded_to"] == "book-01/ch-03"
    assert rows[1]["statement"] == "new"


def test_static_prefix_invariant_across_state_deltas(ws):
    first = assemble(ws, "char-elena", "book-01/ch-01")
    char = ws / "series/bible/characters/char-elena.md"
    text = char.read_text()
    char.write_text(text.replace("---\n", "---\nstate_deltas: [changed]\n"
                                 "epistemic_ledger: [changed]\n", 1))
    second = assemble(ws, "char-elena", "book-01/ch-01")
    assert first["prefix_sha256"] == second["prefix_sha256"]
    assert second["user_turn_anchor"]


def test_multi_book_coordinates(ws):
    (ws / "books/book-02/planning").mkdir(parents=True)
    (ws / "books/book-02/planning/structural-signoff.json").write_text(
        json.dumps({"structure_locked": True, "scene_hashes": {}}))
    assert structure_locked(ws, "book-02")
    ctx = assemble(ws, "char-elena", "book-02/ch-01")
    assert ctx["at"] == "book-02/ch-01"
    state_path = ws / ".harness/pipeline.json"
    state_path.write_text(json.dumps(
        {"stage": "ideation", "history": [], "book": "book-02",
         "mode": "gardener", "target_words": 5000, "stall_counter": 16}))
    status = pipeline_status(ws)
    assert status["length_regime"] == "single-agent"
    assert status["stall_warning"] is True


def test_headless_revise_passes_facts_to_continuity_critic(ws):
    seen_users = []

    def transport(payload):
        system = payload["messages"][0]["content"]
        seen_users.append(payload["messages"][1]["content"])
        content = json.dumps({"issues": []})
        return {"choices": [{"message": {"content": content}}]}

    client = LLMClient(model="m", transport=transport)
    result = revise_scene(ws, DRAFT1, SPEC1, client)
    assert result["ok"]
    assert any("Known facts:" in u for u in seen_users)
    sliced = slice_ledger_for_scene(ws, RAW3, "book-01/ch-03")
    assert len(json.dumps(sliced)) // 4 <= 1800 + 200


def test_decide_applies_search_replace_variant(ws):
    from plotloom.frontmatter import read_markdown
    _, body = read_markdown(ws / DRAFT1)
    anchor = body.split(".")[0] + "."
    staged = ingest_result(ws, "line-editor", DRAFT1, {
        "variants": [
            {"issue_id": "iss-1", "variant_id": "v1_tight",
             "paragraph_index": 0, "search_anchor": anchor,
             "replace_block": anchor.replace("Elena", "Elena Rostova"),
             "rationale": "name"},
            {"issue_id": "iss-1", "variant_id": "v2_short",
             "paragraph_index": 0, "search_anchor": anchor,
             "replace_block": "Elena arrived.",
             "rationale": "tight"}],
        "developmental_escalation": None})
    assert staged["ok"], staged
    pid = staged["staged"]["id"]
    # Ambiguous without --variant
    refused = proposals.decide(ws, pid, True)
    assert not refused["ok"] and "--variant" in refused["message"]
    done = proposals.decide(ws, pid, True, variant_id="v2_short")
    assert done["ok"] and done["applied_variant"] == "v2_short"
    assert "Elena arrived." in (ws / DRAFT1).read_text()
    assert anchor not in (ws / DRAFT1).read_text()


def test_retcon_inherits_story_valid_from():
    from plotloom.epistemic import canon_at
    ledger = {"facts": [{"fact_id": "fact-x", "statement": "old",
                         "story_valid_from": "book-01/ch-01",
                         "source_chunk_id": "a#c000"}],
              "beliefs": [], "reveals": [], "item_states": []}
    merged = _apply(ledger, [{
        "op": "UPDATE", "kind": "fact", "fact_id": "fact-x",
        "statement": "new", "transition_type": "retcon",
        "source_chunk_id": "b#c000"}], "book-01/ch-03")
    at_ch1 = canon_at(merged, "book-01/ch-01")
    assert [f["statement"] for f in at_ch1] == ["new"]
    # Temporal transition keeps scene coordinate instead
    merged2 = _apply(ledger, [{
        "op": "UPDATE", "kind": "fact", "fact_id": "fact-x",
        "statement": "later", "transition_type": "temporal_transition",
        "source_chunk_id": "b#c000"}], "book-01/ch-03")
    assert [f["statement"] for f in canon_at(merged2, "book-01/ch-01")] == ["old"]
    assert [f["statement"] for f in canon_at(merged2, "book-01/ch-03")] == ["later"]


def test_all_skills_have_reference_sheets():
    from plotloom.skills import REFERENCES, SKILLS
    assert len(REFERENCES) == 18
    assert all(s[1] in REFERENCES for s in SKILLS)
    for sheets in REFERENCES.values():
        for text in sheets.values():
            assert 30 < len(text.split()) <= 750


def test_scale_validation_synthetic(ws, tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "scale", Path(__file__).parent.parent
        / "examples/scale_validation.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    report = module.run(tmp_path / "scale", chapters=4,
                        scenes_per_chapter=5, words_per_scene=500)
    assert report["total_words"] >= 10000
    assert report["lint_ok"] and report["ced_ok"] and report["dome_ok"]
    assert report["search_hits"] > 0


def test_hashing_embedding_and_calibration(ws):
    from plotloom.audit import calibrate_ai_patterns, pretag
    from plotloom.retrieval import _hash_embed, hybrid_search
    vec = _hash_embed("harbor ledger")
    assert len(vec) == 512
    hits = hybrid_search(ws, "harbor ledger clerk",
                         until="book-01/ch-02", limit=3)
    assert hits and any("hashing-embedding" in h["sources"]
                        for h in hits)
    cal = calibrate_ai_patterns(ws)
    assert "p90_rate_per_1k" in cal
    tagged = pretag(ws, RAW3)
    assert "coreference" in tagged
