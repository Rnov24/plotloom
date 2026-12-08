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

from .editorial import MAX_REVISIONS, check_revision_round
from .frontmatter import read_markdown
from .indexer import coordinate_of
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


