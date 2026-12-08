"""Two-regime editorial gates (ENG-403, FR-044/045/048/050).

Deterministic parts only: STRUCTURAL_FREEZE gate, churn ceiling,
stet locks, anti-oscillation decision log, max_revisions breaker.
LLM critics are orchestrated by skills, not faked here.
"""
from __future__ import annotations

import difflib
import json
from pathlib import Path

MAX_CHURN = 0.15
MAX_REVISIONS = 2


def churn_ratio(before: str, after: str) -> float:
    """Fraction of words changed (1 - similarity). 0 = identical."""
    a, b = before.split(), after.split()
    if not a and not b:
        return 0.0
    return 1.0 - difflib.SequenceMatcher(None, a, b).ratio()


def structure_locked(root: Path, book: str = "book-01") -> bool:
    """True when STRUCTURAL_FREEZE signoff exists for the book."""
    path = Path(root) / "books" / book / "planning/structural-signoff.json"
    if not path.exists():
        return False
    return bool(json.loads(path.read_text(encoding="utf-8")).get("structure_locked"))


def check_line_edit(root: Path, before: str, after: str,
                    stet_spans: list[str] | None = None,
                    book: str = "book-01") -> dict:
    """GATE-LINE-03: freeze, churn ceiling, and stet-lock checks."""
    problems = []
    if not structure_locked(root, book):
        problems.append("STRUCTURAL_FREEZE not signed off: line editing blocked "
                        "(SKL-012 gate)")
    churn = churn_ratio(before, after)
    if churn > MAX_CHURN:
        problems.append(f"churn {churn:.3f} exceeds max {MAX_CHURN}")
    for span in stet_spans or []:
        if span in before and span not in after:
            problems.append(f"stet_lock violation: {span[:60]!r} was altered")
    return {"ok": not problems, "churn": round(churn, 4),
            "max_churn": MAX_CHURN, "problems": problems}


def check_revision_round(revision_round: int) -> dict:
    """max_revisions = 2 circuit breaker (FR-038)."""
    if revision_round > MAX_REVISIONS:
        return {"ok": False, "action": "escalate_to_human",
                "message": f"revision_round {revision_round} > {MAX_REVISIONS}: "
                           "deadlock, Tier 2 HITL interrupt required"}
    return {"ok": True, "action": "proceed", "revision_round": revision_round}


def log_decision(root: Path, decision: dict) -> dict:
    """Append to decision_log.jsonl; reject A->B->A oscillation."""
    path = Path(root) / ".harness/decision_log.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    history = []
    if path.exists():
        history = [json.loads(line) for line in
                   path.read_text(encoding="utf-8").splitlines() if line.strip()]
    key = (decision.get("location"), decision.get("field"))
    prior_values = [h.get("to") for h in history
                    if (h.get("location"), h.get("field")) == key]
    if len(prior_values) >= 2 and decision.get("to") == prior_values[-2] \
            and decision.get("to") != prior_values[-1]:
        return {"ok": False, "message": "oscillation A->B->A rejected; "
                                        "escalate instead of flip-flopping"}
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(decision, ensure_ascii=False) + "\n")
    return {"ok": True, "logged": decision}
