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
    """Load pipeline state, or defaults for a fresh workspace."""
    path = _state_path(root)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"stage": "ideation", "history": [], "mode": "architect",
            "book": "book-01", "stall_counter": 0, "target_words": 50000}


def _save(root, state):
    _state_path(root).parent.mkdir(parents=True, exist_ok=True)
    _state_path(root).write_text(json.dumps(state, indent=2) + "\n",
                                 encoding="utf-8")


def _gate(root: Path, stage: str, state: dict | None = None) -> dict:
    """Gate that must pass to *leave* `stage`."""
    root = Path(root)
    state = state or load_state(root)
    book = state.get("book", "book-01")
    if stage == "ideation":
        premise = root / f"books/{book}/planning/premise-contract.json"
        if not premise.exists():
            return {"ok": False,
                    "problems": [f"missing {premise.relative_to(root)}"]}
        return validators.validate_premise(premise)
    if stage == "architecture":
        if state.get("mode") == "gardener":
            return {"ok": True, "problems": [],
                    "note": "gardener mode: plot-graph gate relaxed"}
        plot = validators.validate_plot(
            root / f"books/{book}/planning/plot-graph.json",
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
        return validators.validate_developmental(root, book)
    if stage == "line_editing":
        lint = lint_workspace(root)
        return {"ok": lint["ok"],
                "problems": [i["message"] for i in lint["issues"]
                             if i["severity"] == "error"]}
    return {"ok": True, "problems": []}


def status(root: Path) -> dict:
    """Pipeline stage, gate result, stall and length regime."""
    state = load_state(root)
    gate = _gate(root, state["stage"], state) if state["stage"] != "export" \
        else {"ok": True, "problems": []}
    target = state.get("target_words", 50000)
    return {**state, "stages": STAGES, "gate_to_advance": gate,
            "length_regime": "single-agent" if target < 10000
                             else "5-2-3 hybrid",
            "stall_warning": state.get("stall_counter", 0) >= 15}


def advance(root: Path) -> dict:
    """Advance one stage if its gate passes; else count a stall."""
    root = Path(root)
    state = load_state(root)
    current = state["stage"]
    if current == "export":
        return {"ok": False, "message": "already at final stage: export"}
    gate = _gate(root, current, state)
    if not gate["ok"]:
        state["stall_counter"] = state.get("stall_counter", 0) + 1
        _save(root, state)
        return {"ok": False, "stage": current,
                "message": f"gate for {current} failed",
                "stall_counter": state["stall_counter"],
                "problems": gate["problems"]}
    state["stall_counter"] = 0
    nxt = STAGES[STAGES.index(current) + 1]
    state["stage"] = nxt
    state["history"].append({"from": current, "to": nxt})
    _save(root, state)
    return {"ok": True, "stage": nxt, "history": state["history"]}


def pivot_to_architect(root: Path) -> dict:
    """Gardener -> architect: freeze KG entities, scaffold beat sheet."""
    root = Path(root)
    state = load_state(root)
    book = state.get("book", "book-01")
    from .epistemic import load_ledger
    ledger = load_ledger(root)
    entities = sorted({f["fact_id"] for f in ledger.get("facts", [])})
    beat = root / f"books/{book}/planning/beat-sheet.json"
    if not beat.exists() or json.loads(
            beat.read_text(encoding="utf-8")).get("beats") == []:
        beat.parent.mkdir(parents=True, exist_ok=True)
        beat.write_text(json.dumps(
            {"id": "beat-main", "beats": [],
             "frozen_entities": entities}, indent=2) + "\n",
            encoding="utf-8")
    state["mode"] = "architect"
    state["history"].append({"pivot": "gardener->architect",
                             "frozen_entities": len(entities)})
    _save(root, state)
    return {"ok": True, "mode": "architect",
            "frozen_entities": entities}


def escalate_developmental(root: Path) -> dict:
    """Regime B -> A: reopen developmental, unlock signoff, audit."""
    root = Path(root)
    state = load_state(root)
    book = state.get("book", "book-01")
    esc = root / f"books/{book}/planning/developmental-escalation.json"
    if state["stage"] != "line_editing" and not esc.exists():
        return {"ok": False, "message":
                "escalation only from line_editing or with an "
                "escalation file present"}
    signoff_path = root / f"books/{book}/planning/structural-signoff.json"
    if signoff_path.exists():
        signoff = json.loads(signoff_path.read_text(encoding="utf-8"))
        signoff["structure_locked"] = False
        signoff_path.write_text(json.dumps(signoff, indent=2) + "\n",
                                encoding="utf-8")
    from .editorial import log_decision
    log_decision(root, {"location": book, "field": "regime",
                        "from": "line_editing", "to": "developmental",
                        "reason": "developmental escalation"})
    state["stage"] = "developmental"
    state["history"].append({"from": "line_editing",
                             "to": "developmental",
                             "via": "escalate-developmental"})
    _save(root, state)
    return {"ok": True, "stage": "developmental"}
