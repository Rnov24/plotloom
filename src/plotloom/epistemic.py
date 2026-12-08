"""3-plane epistemic memory (ENG-201, FR-025/026).

Canon_True vs Belief[char] vs Syuzhet_Revealed, point-in-time by
coordinate. The drafting slice for a POV contains only what that
character knows/believes/suspects at T_scene — never raw canon,
never facts learned later. That is the anti-omniscience-bleed gate.
"""
from __future__ import annotations

import json
from pathlib import Path

from .indexer import coord_key


def load_ledger(root: Path) -> dict:
    """Load series/bible/state-ledger.json (empty ledger if absent)."""
    path = Path(root) / "series/bible/state-ledger.json"
    if not path.exists():
        return {"facts": [], "beliefs": [], "reveals": [], "item_states": []}
    return json.loads(path.read_text(encoding="utf-8"))


def canon_at(ledger: dict, at: str) -> list[dict]:
    """Facts objectively true at coordinate `at` (current tx view)."""
    key = coord_key(at)
    out = []
    for f in ledger.get("facts", []):
        if f.get("tx_recorded_to"):  # retconned away
            continue
        if coord_key(f["story_valid_from"]) > key:
            continue
        if f.get("story_valid_to") and coord_key(f["story_valid_to"]) <= key:
            continue
        out.append(f)
    return out


def belief_slice(ledger: dict, char_id: str, at: str) -> list[dict]:
    """What `char_id` holds at `at`, joined with fact statements."""
    key = coord_key(at)
    facts = {f["fact_id"]: f for f in ledger.get("facts", [])}
    out = []
    for b in ledger.get("beliefs", []):
        if b["char_id"] != char_id or b["status"] == "unaware":
            continue
        if b.get("learned_at") and coord_key(b["learned_at"]) > key:
            continue  # not learned yet: hard filter, no secret leak
        fact = facts.get(b["fact_id"], {})
        out.append({**b, "statement": fact.get("statement", "")})
    return out


def revealed_at(ledger: dict, at: str) -> list[dict]:
    """Coordinate where a fact is revealed to the reader, if any."""
    key = coord_key(at)
    return [r for r in ledger.get("reveals", [])
            if coord_key(r["revealed_at"]) <= key]


def dramatic_irony(ledger: dict, char_id: str, at: str) -> list[dict]:
    """Canon facts true at `at` that the POV does not know: irony fuel,
    and exactly what must NOT enter that POV's drafting context."""
    known = {b["fact_id"] for b in belief_slice(ledger, char_id, at)
             if b["status"] == "knows"}
    return [f for f in canon_at(ledger, at) if f["fact_id"] not in known]


def item_state_at(ledger: dict, item_id: str, at: str) -> dict | None:
    """Latest recorded state of a key item at a coordinate."""
    key = coord_key(at)
    states = [s for s in ledger.get("item_states", [])
              if s["item_id"] == item_id and coord_key(s["at"]) <= key]
    return max(states, key=lambda s: coord_key(s["at"]), default=None)
