"""Macro-SOP state machine (ENG-401, FR-034).

Stages advance only when their gate artifacts validate. State lives
in .harness/pipeline.json; advancing out of order or past a failed
gate is refused with the reason, never silently allowed.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import validators
from .audit import ced_audit, dome_check
from .lint import lint_workspace

STAGES = ["ideation", "architecture", "drafting", "continuity",
          "evaluation", "developmental", "line_editing", "export"]


def _state_path(root):
    return Path(root) / ".harness/pipeline.json"


def load_state(root: Path) -> dict:
    path = _state_path(root)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"stage": "ideation", "history": []}


def _gate(root: Path, stage: str) -> dict:
    """Gate that must pass to *leave* `stage`."""
    root = Path(root)
    if stage == "ideation":
        return validators.validate_premise(
            root / "books/book-01/planning/premise-contract.json")
    if stage == "architecture":
        plot = validators.validate_plot(
            root / "books/book-01/planning/plot-graph.json",
            root / "series/bible/threads/obligations.json")
        world = validators.validate_world(
            root / "series/locked/world-invariants.json")
        return {"ok": plot["ok"] and world["ok"],
                "problems": plot["problems"] + world["problems"]}
    if stage == "drafting":
        raw = list(root.glob("books/book-*/raw/ch-*/sc-*.md"))
        return {"ok": bool(raw),
                "problems": [] if raw else ["no accepted scenes in raw/ yet"]}
    if stage == "continuity":
        cont = validators.validate_continuity(
            root / "series/bible/state-ledger.json")
        dome = dome_check(root)
        return {"ok": cont["ok"] and dome["ok"],
                "problems": cont["problems"] +
                [p["detail"] for p in dome["problems"]]}
    if stage == "evaluation":
        ced = ced_audit(root)
        return {"ok": ced["ok"],
                "problems": [] if ced["ok"] else
                [f"CED {ced['ced_per_10k']} > target {ced['target']}"]}
    if stage == "developmental":
        return validators.validate_developmental(root)
    if stage == "line_editing":
        lint = lint_workspace(root)
        return {"ok": lint["ok"],
                "problems": [i["message"] for i in lint["issues"]
                             if i["severity"] == "error"]}
    return {"ok": True, "problems": []}


def status(root: Path) -> dict:
    state = load_state(root)
    gate = _gate(root, state["stage"]) if state["stage"] != "export" \
        else {"ok": True, "problems": []}
    return {**state, "stages": STAGES, "gate_to_advance": gate}


def advance(root: Path) -> dict:
    root = Path(root)
    state = load_state(root)
    current = state["stage"]
    if current == "export":
        return {"ok": False, "message": "already at final stage: export"}
    gate = _gate(root, current)
    if not gate["ok"]:
        return {"ok": False, "stage": current,
                "message": f"gate for {current} failed",
                "problems": gate["problems"]}
    nxt = STAGES[STAGES.index(current) + 1]
    state["stage"] = nxt
    state["history"].append({"from": current, "to": nxt})
    _state_path(root).parent.mkdir(parents=True, exist_ok=True)
    _state_path(root).write_text(json.dumps(state, indent=2) + "\n",
                                 encoding="utf-8")
    return {"ok": True, "stage": nxt, "history": state["history"]}
