"""HITL proposal queue (FR-022/049 CLI, ENG-204/403).

Agents stage proposals in .harness/proposals/; only a human approval
promotes a draft to raw/ (Tier 3b) or a proposal into the bible
(Tier 1). There is deliberately no auto-approve path.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from jsonschema import Draft202012Validator

from .schemas import SCHEMAS


def _dir(root: Path) -> Path:
    d = Path(root) / ".harness/proposals"
    d.mkdir(parents=True, exist_ok=True)
    return d


def stage(root: Path, proposal: dict) -> dict:
    errors = list(Draft202012Validator(SCHEMAS["revision-proposal"])
                  .iter_errors(proposal))
    if errors:
        return {"ok": False, "problems": [e.message for e in errors]}
    if proposal.get("kind") == "canon_promotion":
        cites = proposal.get("citations", [])
        if not any("/raw/" in c or c.startswith("series/locked/")
                   for c in cites):
            return {"ok": False, "problems": [
                "canon_promotion must cite books/*/raw/ or "
                "series/locked/ (R12); drafts/planning citations refused"]}
    proposal = {**proposal, "status": "pending"}
    path = _dir(root) / f"{proposal['id']}.json"
    path.write_text(json.dumps(proposal, indent=2) + "\n", encoding="utf-8")
    return {"ok": True, "staged": str(path), "proposal": proposal}


def list_proposals(root: Path) -> list[dict]:
    out = []
    for path in sorted(_dir(root).glob("prop-*.json")):
        # Only proposal records; staged payloads (e.g. merged ledgers
        # from the consolidator) live beside them and are not proposals.
        data = json.loads(path.read_text(encoding="utf-8"))
        if "status" in data and "kind" in data:
            out.append(data)
    return out


def decide(root: Path, proposal_id: str, approve: bool) -> dict:
    root = Path(root)
    path = _dir(root) / f"{proposal_id}.json"
    if not path.exists():
        return {"ok": False, "message": f"no such proposal: {proposal_id}"}
    proposal = json.loads(path.read_text(encoding="utf-8"))
    if proposal["status"] != "pending":
        return {"ok": False, "message": f"proposal already {proposal['status']}"}
    if not approve:
        proposal["status"] = "rejected"
        path.write_text(json.dumps(proposal, indent=2) + "\n", encoding="utf-8")
        return {"ok": True, "proposal": proposal}
    src, dst = root / proposal["source_path"], root / proposal["target_path"]
    if not src.exists():
        return {"ok": False, "message": f"source missing: {proposal['source_path']}"}
    # Tier guard: promotion targets are raw/ or bible/ only, never locked/.
    target = proposal["target_path"]
    if "series/locked/" in target or target.startswith("craft/"):
        return {"ok": False, "message": "Tier 0 is immutable; promotion refused"}
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    proposal["status"] = "approved"
    path.write_text(json.dumps(proposal, indent=2) + "\n", encoding="utf-8")
    return {"ok": True, "proposal": proposal, "promoted_to": target}
