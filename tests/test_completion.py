"""Tests for the completion slice: hybrid retrieval, CED/DOME,
telemetry, pipeline, export, trust, SKL-013..018."""
import importlib.util
import json
import zipfile
from pathlib import Path

import pytest

from plotloom import pipeline, validators as v
from plotloom.audit import ced_audit, dome_check, pretag, telemetry
from plotloom.cli import main
from plotloom.export import export_all
from plotloom.indexer import build_index
from plotloom.retrieval import hybrid_search
from plotloom.scaffold import init_workspace
from plotloom.trust import verify_skills


@pytest.fixture()
def ws(tmp_path):
    spec = importlib.util.spec_from_file_location(
        "run3", Path(__file__).parent.parent / "examples/run_three_chapters.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    root = tmp_path / "run"
    module.run(root)
    build_index(root)
    return root


def test_hybrid_search_fuses_and_filters(ws):
    hits = hybrid_search(ws, "harbor ledger clerk", until="book-01/ch-02")
    assert hits
    assert all("/ch-03/" not in h["path"] for h in hits)
    assert any("bm25" in h["sources"] or "tfidf" in h["sources"] for h in hits)


def test_ced_and_dome_clean_on_demo(ws):
    ced = ced_audit(ws)
    assert ced["ok"] and ced["ced_per_10k"] == 0.0
    assert dome_check(ws)["ok"]


def test_ced_catches_premature_reveal(ws):
    # Leak the ch-03 secret into ch-01 raw prose.
    scene = ws / "books/book-01/raw/ch-01/sc-01-arrival.md"
    scene.write_text(scene.read_text() +
                     "\nThe harbor ledger was forged by the syndicate clerk.\n")
    ced = ced_audit(ws)
    assert not ced["ok"]
    assert any(e["kind"] == "premature_reveal" for e in ced["errors"])


def test_telemetry_and_pretag(ws):
    tele = telemetry(ws)
    assert tele["total_words"] > 1500 and len(tele["scenes"]) == 3
    tags = pretag(ws, "books/book-01/raw/ch-02/sc-01-clerk.md")
    assert tags["dialogue_lines"] > 10
    assert any(e["name"] == "Elena" for e in tags["entities"])


def test_pipeline_advances_through_gates(ws):
    seen = []
    for _ in range(7):
        result = pipeline.advance(ws)
        assert result["ok"], result
        seen.append(result["stage"])
    assert seen[-1] == "export"
    assert not pipeline.advance(ws)["ok"]  # final stage


def test_pipeline_refuses_failed_gate(tmp_path):
    init_workspace(tmp_path)  # placeholder premise
    result = pipeline.advance(tmp_path)
    assert not result["ok"] and result["problems"]


def test_export_all_formats(ws):
    result = export_all(ws)
    assert result["ok"] and result["chapters"] == 3
    by_ext = {Path(f).suffix: Path(f) for f in result["files"]}
    assert set(by_ext) == {".md", ".epub", ".docx", ".pdf"}
    assert "Chapter 3" in by_ext[".md"].read_text()
    with zipfile.ZipFile(by_ext[".epub"]) as z:
        assert "OEBPS/content.opf" in z.namelist()
        assert z.read("mimetype") == b"application/epub+zip"
    with zipfile.ZipFile(by_ext[".docx"]) as z:
        assert "word/document.xml" in z.namelist()
    assert by_ext[".pdf"].read_bytes().startswith(b"%PDF-1.4")


def test_webnovel_export_packages_only_selected_raw_chapters(tmp_path, capsys):
    book = tmp_path / "books/book-02"
    for relative, body in (
        ("raw/ch-02/sc-01-opening.md", "The café opened."),
        ("raw/ch-02/sc-02-guest.md", "A guest arrived."),
        ("raw/ch-10/sc-01-ending.md", "The café closed."),
        ("drafts/ch-02/sc-03-draft.md", "An unpublished draft."),
    ):
        scene = book / relative
        scene.parent.mkdir(parents=True, exist_ok=True)
        scene.write_text(f"---\nstatus: draft\n---\n{body}\n", encoding="utf-8")
    other = tmp_path / "books/book-01/raw/ch-01/sc-01-other.md"
    other.parent.mkdir(parents=True)
    other.write_text("Another book.", encoding="utf-8")

    assert main(["export", str(tmp_path), "--book", "book-02",
                 "--format", "webnovel"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["chapters"] == 2
    with zipfile.ZipFile(result["files"][0]) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        assert manifest["book"] == "book-02"
        assert [chapter["source"] for chapter in manifest["chapters"]] == [
            "ch-02", "ch-10"]
        assert set(archive.namelist()) == {
            "manifest.json", "chapters/0001.md", "chapters/0002.md"}
        assert archive.read("chapters/0001.md").decode("utf-8") == (
            "The café opened.\n\n* * *\n\nA guest arrived.\n")
        assert archive.read("chapters/0002.md").decode("utf-8") == "The café closed.\n"


def test_trust_gate(ws):
    from plotloom.trust import verify_skills
    assert verify_skills(ws, pin=True)["ok"]
    assert verify_skills(ws)["ok"]



def test_skills_013_to_018_validators(ws, tmp_path):
    assert v.validate_positioning(
        ws / "craft/positioning-brief.json")["ok"] is False  # no bisac/comps
    brief = tmp_path / "brief.json"
    brief.write_text(json.dumps({
        "id": "positioning-main", "persona_cluster": "commercial",
        "bisac": ["FIC022000"], "comp_titles": ["A Real Comp"]}))
    assert v.validate_positioning(brief)["ok"]
    assert v.validate_syuzhet(ws / "series/bible/state-ledger.json")["ok"]
    assert v.validate_hooks(
        ws / "books/book-01/raw/ch-01/sc-01-arrival.md")["ok"]
    ensemble = tmp_path / "ensemble.json"
    ensemble.write_text(json.dumps({"proposals": [
        {"char_id": "char-elena", "action": "confronts Pell at dawn"}]}))
    assert v.validate_ensemble(ensemble)["ok"]
    retcon = v.validate_retcon(ws, "char-elena")
    assert retcon["ok"] and "blast_radius" in retcon["metrics"]


