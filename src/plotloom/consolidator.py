"""Async post-chapter consolidator (ENG-204, FR-029/030).

The LLM only *proposes* fact operations (ADD/UPDATE/DELETE/NOOP).
Deterministic FactTrack-style validation runs before anything is
staged, and the merged ledger lands in .harness/proposals/ for
human approval. Canon is never mutated by this module.
"""
from __future__ import annotations

import json
import re
from copy import deepcopy
from pathlib import Path

from . import proposals
from .epistemic import load_ledger
from .frontmatter import read_markdown
from .indexer import coordinate_of, coord_key
from .llm import LLMClient
from .validators import validate_continuity

SYSTEM = """You are a narrative continuity extractor. Read the scene and \
the existing state ledger. Return ONLY JSON:
{"operations": [
  {"op": "ADD|UPDATE|DELETE|NOOP", "kind": "fact|belief|reveal|item",
   "fact_id": "fact-<slug>", "statement": "...",
   "char_id": "char-<slug>", "status": "knows|believes_false|suspects|unaware",
   "learned_at": "book-01/ch-01", "revealed_at": "book-01/ch-01",
   "item_id": "obj-<slug>", "state": "...", "at": "book-01/ch-01",
   "source_chunk_id": "<scene path>#c000"}
]}
Rules: extract only what the scene establishes on the page. A character
knows a fact only if the scene shows them learning it. Every operation
must cite the scene path in source_chunk_id. Use existing fact_ids when
the fact already exists. When in doubt, NOOP.
3-Way Epistemic Gate: quoted or focalized false statements are beliefs
(kind "belief", status "believes_false" or "asserts_falsely"), never
Canon_True contradictions. UPDATE on a fact needs transition_type
"temporal_transition" or "retcon" and never overwrites history."""


def _validate_ops(ops, ledger, scene_rel, scene_coord):
    """Deterministic checks on consolidator operations before staging."""
    problems = []
    facts = {f["fact_id"]: f for f in ledger.get("facts", [])}
    for i, op in enumerate(ops):
        where = f"operation {i}"
        if op.get("op") not in ("ADD", "UPDATE", "DELETE", "NOOP"):
            problems.append(f"{where}: unknown op {op.get('op')!r}")
            continue
        if op["op"] == "NOOP":
            continue
        if op.get("kind") not in ("fact", "belief", "reveal", "item"):
            problems.append(f"{where}: unknown kind {op.get('kind')!r}")
            continue
        cite = op.get("source_chunk_id", "")
        if not cite.startswith(scene_rel):
            problems.append(f"{where}: citation {cite!r} does not point at "
                            f"the scene {scene_rel}")
        fid = op.get("fact_id", "")
        if op["kind"] in ("fact", "belief", "reveal") and \
                not re.match(r"^fact-[a-z0-9-]+$", fid or ""):
            problems.append(f"{where}: bad fact_id {fid!r}")
        if op["kind"] == "fact" and op["op"] == "ADD":
            if fid in facts and facts[fid]["statement"] != op.get("statement"):
                problems.append(f"{where}: ADD {fid} contradicts existing "
                                "statement; use UPDATE with a retcon rationale")
            if not op.get("statement"):
                problems.append(f"{where}: ADD fact without statement")
        if op["kind"] == "fact" and op["op"] in ("UPDATE", "DELETE") \
                and fid not in facts:
            problems.append(f"{where}: {op['op']} unknown fact {fid}")
        if op["kind"] == "fact" and op["op"] == "UPDATE" and \
                op.get("transition_type") not in (
                    "temporal_transition", "retcon", None):
            problems.append(f"{where}: bad transition_type "
                            f"{op.get('transition_type')!r}")
        if op["kind"] == "belief":
            if not re.match(r"^char-[a-z0-9-]+$", op.get("char_id", "")):
                problems.append(f"{where}: bad char_id {op.get('char_id')!r}")
            learned = op.get("learned_at", scene_coord)
            if coord_key(learned) > coord_key(scene_coord):
                problems.append(f"{where}: learned_at {learned} is after the "
                                f"scene {scene_coord} (future knowledge)")
        if op["kind"] == "reveal" and op.get("revealed_at") and \
                coord_key(op["revealed_at"]) > coord_key(scene_coord):
            problems.append(f"{where}: revealed_at after the scene")
    return problems


def _apply(ledger, ops, scene_coord):
    """Apply validated ops to a copy of the ledger (bitemporal)."""
    merged = deepcopy(ledger)
    merged.setdefault("item_states", [])
    for op in ops:
        if op["op"] == "NOOP":
            continue
        kind, fid = op["kind"], op.get("fact_id")
        if kind == "fact":
            if op["op"] == "ADD" and fid not in {f["fact_id"] for f in merged["facts"]}:
                merged["facts"].append({
                    "fact_id": fid, "statement": op["statement"],
                    "story_valid_from": op.get("story_valid_from", scene_coord),
                    "source_chunk_id": op["source_chunk_id"]})
            elif op["op"] == "UPDATE":
                # REV-05: bitemporal, never overwrite in place.
                prior_valid_from = scene_coord
                for f in merged["facts"]:
                    if f["fact_id"] == fid and not f.get("tx_recorded_to"):
                        prior_valid_from = f.get("story_valid_from",
                                                 scene_coord)
                        if op.get("transition_type") == "temporal_transition":
                            f["story_valid_to"] = scene_coord
                        else:
                            f["tx_recorded_to"] = scene_coord
                # Retcon rewrites history: replacement inherits the
                # original story_valid_from so canon_at(past) sees it.
                # Temporal transition starts at the scene coordinate.
                if op.get("transition_type") == "temporal_transition":
                    valid_from = op.get("story_valid_from", scene_coord)
                else:
                    valid_from = op.get("story_valid_from",
                                        prior_valid_from)
                merged["facts"].append({
                    "fact_id": fid,
                    "statement": op.get("statement", ""),
                    "story_valid_from": valid_from,
                    "source_chunk_id": op["source_chunk_id"],
                    "transition_type": op.get("transition_type", "retcon")})
            elif op["op"] == "DELETE":
                # Bitemporal tombstone, never a hard delete.
                for f in merged["facts"]:
                    if f["fact_id"] == fid:
                        f["tx_recorded_to"] = scene_coord
        elif kind == "belief" and op["op"] in ("ADD", "UPDATE"):
            merged["beliefs"] = [b for b in merged["beliefs"]
                                 if not (b["char_id"] == op["char_id"]
                                         and b["fact_id"] == fid)]
            merged["beliefs"].append({
                "char_id": op["char_id"], "fact_id": fid,
                "status": op.get("status", "knows"),
                "learned_at": op.get("learned_at", scene_coord),
                "source_chunk_id": op["source_chunk_id"]})
        elif kind == "reveal" and op["op"] == "ADD":
            if fid not in {r["fact_id"] for r in merged["reveals"]}:
                merged["reveals"].append({
                    "fact_id": fid,
                    "revealed_at": op.get("revealed_at", scene_coord)})
        elif kind == "item" and op["op"] in ("ADD", "UPDATE"):
            merged["item_states"].append({
                "item_id": op["item_id"], "state": op["state"],
                "at": op.get("at", scene_coord),
                "holder_id": op.get("holder_id")})
    return merged


def consolidate_scene(root: Path, scene_rel: str,
                      client: LLMClient | None = None) -> dict:
    """Headless fallback: LLM proposes ops, gates validate, HITL stages."""
    root = Path(root)
    client = client or LLMClient()
    scene_path = root / scene_rel
    _, body = read_markdown(scene_path)
    ledger = load_ledger(root)
    scene_coord = "/".join(coordinate_of(scene_rel).split("/")[:2])
    sliced = slice_ledger_for_scene(root, scene_rel, scene_coord)
    user = (f"Scene path: {scene_rel}\nScene coordinate: {scene_coord}\n\n"
            f"Ledger slice (1-hop):\n{json.dumps(sliced, indent=2)}\n\n"
            f"Scene:\n{body}")
    out = client.chat_json("consolidator", SYSTEM, user)
    ops = out.get("operations")
    if not isinstance(ops, list):
        return {"ok": False, "problems": ["LLM output has no operations list"]}
    problems = _validate_ops(ops, ledger, scene_rel, scene_coord)
    if problems:
        return {"ok": False, "problems": problems, "operations": ops}
    merged = _apply(ledger, ops, scene_coord)
    # Post-fact validation: the merged ledger must pass SKL-009.
    tmp = root / ".harness/proposals" / "merged-ledger-check.json"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(json.dumps(merged, indent=2), encoding="utf-8")
    check = validate_continuity(tmp)
    tmp.unlink()
    if not check["ok"]:
        return {"ok": False, "problems": check["problems"], "operations": ops}
    effective = [o for o in ops if o["op"] != "NOOP"]
    if not effective:
        return {"ok": True, "staged": None, "operations": ops,
                "message": "no canon changes proposed"}
    slug = scene_coord.replace("/", "-")
    merged_rel = f".harness/proposals/ledger-{slug}.json"
    (root / merged_rel).write_text(json.dumps(merged, indent=2) + "\n",
                                   encoding="utf-8")
    staged = proposals.stage(root, {
        "id": f"prop-ledger-{slug}", "kind": "canon_promotion",
        "source_path": merged_rel,
        "target_path": "series/bible/state-ledger.json",
        "rationale": f"Consolidator extracted {len(effective)} operation(s) "
                     f"from {scene_rel}; human approval required.",
        "citations": [scene_rel], "status": "pending"})
    return {"ok": staged["ok"], "staged": staged.get("proposal"),
            "operations": ops}


def slice_ledger_for_scene(root, scene_rel, coordinate=None,
                           max_tokens: int = 1800) -> dict:
    """Bounded 1-hop ledger slice for verifier packets (REV-05).

    Only facts/beliefs/items referencing entities mentioned in the
    scene text (or fact_ids whose slug words appear), capped so the
    serialized slice stays under max_tokens estimated tokens.
    """
    root = Path(root)
    ledger = load_ledger(root)
    _, body = read_markdown(root / scene_rel)
    text = body.lower()
    def mentioned(fid):
        words = [w for w in fid.replace("fact-", "").split("-") if len(w) > 2]
        return any(w in text for w in words)
    facts = [f for f in ledger.get("facts", [])
             if mentioned(f["fact_id"]) and not f.get("tx_recorded_to")]
    fact_ids = {f["fact_id"] for f in facts}
    beliefs = [b for b in ledger.get("beliefs", [])
               if b["fact_id"] in fact_ids]
    items = [i for i in ledger.get("item_states", [])
             if mentioned(i.get("item_id", ""))]
    sliced = {"facts": facts, "beliefs": beliefs,
              "reveals": [r for r in ledger.get("reveals", [])
                          if r["fact_id"] in fact_ids],
              "item_states": items}
    while len(json.dumps(sliced)) // 4 > max_tokens and sliced["facts"]:
        sliced["facts"].pop()
    return sliced
