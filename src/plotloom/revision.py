"""Revision loop with CLI-enforced max_revisions = 2 (FR-038).

Flow per round: deterministic scene validation + blinded critics.
If blockers/majors remain and revision_round < 2, the writer role
revises the *draft* (Tier 3a only, backup kept) and the queue round
increments. At round 2 with issues remaining, the loop halts and
escalates to the human instead of looping or overwriting.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from .consolidator import slice_ledger_for_scene
from .critic import critique_scene
from .editorial import MAX_REVISIONS, check_revision_round
from .frontmatter import read_markdown
from .indexer import coordinate_of
from .llm import LLMClient
from .validators import validate_scene

WRITER_SYSTEM = """You are a scene writer revising a draft. Fix only the \
listed problems. Preserve voice, facts, and everything not flagged. \
Return unconstrained Markdown prose only: no JSON, no code fences, \
no commentary."""


def _queue_path(root: Path) -> Path:
    return root / ".harness/scene_queue.json"


def _load_queue(root: Path) -> dict:
    path = _queue_path(root)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"id": "queue-main", "queue": []}


def _save_queue(root: Path, queue: dict) -> None:
    _queue_path(root).parent.mkdir(parents=True, exist_ok=True)
    _queue_path(root).write_text(json.dumps(queue, indent=2) + "\n",
                                 encoding="utf-8")


def queue_entry(root: Path, coordinate: str) -> dict:
    """Get or create the revision-queue entry for a coordinate."""
    queue = _load_queue(root)
    for entry in queue["queue"]:
        if entry["coordinate"] == coordinate:
            return entry
    entry = {"coordinate": coordinate, "status": "drafting",
             "revision_round": 0}
    queue["queue"].append(entry)
    _save_queue(root, queue)
    return entry


def _set_entry(root: Path, coordinate: str, **fields) -> None:
    queue = _load_queue(root)
    for entry in queue["queue"]:
        if entry["coordinate"] == coordinate:
            entry.update(fields)
    _save_queue(root, queue)


def revise_scene(root: Path, scene_rel: str, spec_rel: str | None = None,
                 client: LLMClient | None = None) -> dict:
    """Headless revision loop; halts at max_revisions=2."""
    root = Path(root)
    client = client or LLMClient()
    if "/drafts/" not in scene_rel:
        return {"ok": False, "problems": [
            "revision loop writes drafts only (Tier 3a); "
            f"{scene_rel} is not under drafts/"]}
    coordinate = "/".join(coordinate_of(scene_rel).split("/")[:2])
    entry = queue_entry(root, coordinate)
    history = []
    while True:
        round_no = entry["revision_round"]
        gate = check_revision_round(round_no)
        if not gate["ok"]:
            _set_entry(root, coordinate, status="blocked")
            return {"ok": False, "action": "escalate_to_human",
                    "revision_round": round_no, "history": history,
                    "message": gate["message"]}
        validation = validate_scene(
            root / scene_rel, root / spec_rel if spec_rel else None)
        facts = slice_ledger_for_scene(root, scene_rel, coordinate)
        critique = critique_scene(
            root, scene_rel,
            facts_context=json.dumps(facts, indent=2), client=client)
        if not critique["ok"]:
            return {"ok": False, "problems": critique["problems"],
                    "history": history}
        serious = [i for i in critique["issues"]
                   if i["severity"] in ("blocker", "major")]
        history.append({"round": round_no,
                        "validation_ok": validation["ok"],
                        "problems": validation["problems"],
                        "serious_issues": len(serious)})
        if validation["ok"] and not serious:
            _set_entry(root, coordinate, status="awaiting_hitl")
            return {"ok": True, "action": "awaiting_hitl",
                    "revision_round": round_no, "history": history}
        if round_no >= MAX_REVISIONS:
            _set_entry(root, coordinate, status="blocked")
            return {"ok": False, "action": "escalate_to_human",
                    "revision_round": round_no, "history": history,
                    "message": f"issues remain at revision_round {round_no} "
                               f"(max {MAX_REVISIONS}); Tier 2 HITL interrupt"}
        # Writer revises the draft; keep a backup of every round.
        scene_path = root / scene_rel
        fm, body = read_markdown(scene_path)
        backup = scene_path.with_name(f"{scene_path.stem}-round{round_no}.md")
        shutil.copyfile(scene_path, backup)
        problems = validation["problems"] + [
            f"[{i['severity']}] {i['category']}: {i['evidence']}"
            for i in serious]
        prose = client.chat_text(
            "writer", WRITER_SYSTEM,
            "Problems to fix:\n- " + "\n- ".join(problems)
            + f"\n\nDraft:\n{body}").strip()
        if prose.startswith("```"):
            prose = prose.strip("`")
            prose = prose[prose.find("\n") + 1:] if "\n" in prose else prose
            prose = prose.strip()
        if not prose:
            return {"ok": False, "problems": ["writer returned no prose"],
                    "history": history}
        front = ""
        if fm:
            import yaml
            front = "---\n" + yaml.safe_dump(fm, sort_keys=False) + "---\n"
        scene_path.write_text(front + prose + "\n", encoding="utf-8")
        entry = {**entry, "revision_round": round_no + 1}
        _set_entry(root, coordinate, revision_round=round_no + 1,
                   status="auditing")
