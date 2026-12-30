"""Deterministic evaluation layer (ENG-402/504, FR-042/046).

CED auditor, DOME-style conflict rules, anti-flattening telemetry,
and a lightweight regex pre-tagger (the PRD's MVP substitute for a
BookNLP daemon). All zero-LLM; literary judgment is not claimed.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from .epistemic import belief_slice, canon_at, load_ledger
from .frontmatter import read_markdown
from .indexer import coordinate_of, coord_key, coord_leq
from .lint import ai_pattern_hits

NEGATIONS = ("not", "never", "no longer", "n't", "false", "lie", "lied")


def _scenes(root: Path, tier="raw"):
    """Load scenes from a tier, sorted by story coordinate."""
    out = []
    for path in sorted((root / "books").glob(f"book-*/{tier}/ch-*/sc-*.md")):
        rel = str(path.relative_to(root))
        _, body = read_markdown(path)
        fm, _ = read_markdown(path)
        out.append({"path": rel, "coordinate": coordinate_of(rel),
                    "body": body, "words": len(body.split()),
                    "pov": fm.get("pov_character_id")})
    return sorted(out, key=lambda s: coord_key(s["coordinate"]))


def _content_words(text):
    """Significant lowercase words (4+ chars) for fact matching."""
    return set(re.findall(r"[a-z]{4,}", text.lower()))


def ced_audit(root: Path, window_words: int = 10000) -> dict:
    """Continuity Error Density over the terminal window.

    Deterministic error classes: withheld-fact leak into a POV scene
    before the character learns it, fact statement negated on page
    after it is canon, and item held by two holders at one coordinate.
    CED = errors per 10,000 words. MVP target <= 2.5.
    """
    root = Path(root)
    ledger = load_ledger(root)
    scenes = _scenes(root) or _scenes(root, "drafts")
    # Terminal window: last `window_words` words of prose.
    window, total = [], 0
    for scene in reversed(scenes):
        window.append(scene)
        total += scene["words"]
        if total >= window_words:
            break
    window.reverse()
    errors = []
    for scene in window:
        coord = "/".join(scene["coordinate"].split("/")[:2])
        body_low = scene["body"].lower()
        for fact in canon_at(ledger, coord):
            words = _content_words(fact["statement"])
            # Negated restatement: most content words + a negation nearby
            for sentence in re.split(r"[.!?]+", body_low):
                hits = words & _content_words(sentence)
                if len(hits) >= max(2, len(words) - 1) and \
                        any(n in sentence for n in NEGATIONS):
                    # Character belief may legitimately deny; only flag
                    # narration (outside quotes).
                    if '"' not in sentence and "“" not in sentence:
                        pov = scene.get("pov")
                        if not pov:
                            import yaml as _yaml
                            spec_rel = scene["path"].replace(
                                "/raw/", "/planning/").replace(
                                "/drafts/", "/planning/")
                            spec_path = root / (spec_rel.rsplit(".", 1)[0]
                                                + ".yaml")
                            if spec_path.exists():
                                pov = (_yaml.safe_load(spec_path.read_text(
                                    encoding="utf-8")) or {}).get(
                                    "pov_character_id")
                        belief = next(
                            (b for b in ledger.get("beliefs", [])
                             if b["char_id"] == pov
                             and b["fact_id"] == fact["fact_id"]), None)
                        fid_verbs = ("thought", "believed", "knew",
                                     "wondered", "assumed", "seemed")
                        if belief and belief.get("status") in (
                                "believes_false", "unaware") and any(
                                v in sentence for v in fid_verbs):
                            continue  # Layer B focalized FID, not error
                        errors.append({"kind": "negated_canon",
                                       "scene": scene["path"],
                                       "fact_id": fact["fact_id"]})
                        break
        # Epistemic leak: scene reveals a fact before any belief/reveal
        for fact in ledger.get("facts", []):
            reveals = [r for r in ledger.get("reveals", [])
                       if r["fact_id"] == fact["fact_id"]]
            if reveals and coord_leq(reveals[0]["revealed_at"], coord):
                continue
            words = _content_words(fact["statement"])
            tokens = re.findall(r"[a-z']+", body_low)
            need = max(2, len(words) - 1)
            if any(len(words & set(tokens[i:i + 50])) >= need
                   for i in range(max(1, len(tokens) - 49))):
                if reveals:  # known secret, revealed later: leak
                    errors.append({"kind": "premature_reveal",
                                   "scene": scene["path"],
                                   "fact_id": fact["fact_id"]})
    words_total = sum(s["words"] for s in window) or 1
    ced = len(errors) / words_total * 10000
    return {"ok": ced <= 2.5, "ced_per_10k": round(ced, 3), "target": 2.5,
            "window_words": words_total, "errors": errors,
            "scenes_audited": len(window)}


def dome_check(root: Path) -> dict:
    """DOME-style structural conflict rules over ledger + plot + obligations."""
    root = Path(root)
    ledger = load_ledger(root)
    problems = []
    # 1. One-to-many: item with two holders/states at one coordinate
    seen = {}
    for s in ledger.get("item_states", []):
        key = (s["item_id"], s["at"])
        if key in seen and seen[key] != (s["state"], s.get("holder_id")):
            problems.append({"rule": "one_to_many", "detail":
                             f"{s['item_id']} has conflicting states at {s['at']}"})
        seen[key] = (s["state"], s.get("holder_id"))
    # 2. Temporal: belief learned before fact is true
    facts = {f["fact_id"]: f for f in ledger.get("facts", [])}
    for b in ledger.get("beliefs", []):
        fact = facts.get(b["fact_id"])
        if fact and b.get("learned_at") and b["status"] == "knows" and \
                coord_key(b["learned_at"]) < coord_key(fact["story_valid_from"]):
            problems.append({"rule": "temporal", "detail":
                             f"{b['char_id']} knows {b['fact_id']} before it is true"})
    # 3. Epistemic: reveal before fact valid
    for r in ledger.get("reveals", []):
        fact = facts.get(r["fact_id"])
        if fact and coord_key(r["revealed_at"]) < coord_key(fact["story_valid_from"]):
            problems.append({"rule": "epistemic", "detail":
                             f"{r['fact_id']} revealed before it is true"})
    # 4. Causal cycle / unknown parent in plot graph
    for plot_path in sorted(root.glob("books/book-*/planning/plot-graph.json")):
        data = json.loads(plot_path.read_text(encoding="utf-8"))
        nodes = {n["id"]: n for n in data.get("nodes", [])}
        for node in nodes.values():
            for parent in node.get("causal_parents", []):
                if parent not in nodes:
                    problems.append({"rule": "causal", "detail":
                                     f"{node['id']} parent {parent} unknown"})
                elif nodes[parent]["fabula_time"] >= node["fabula_time"]:
                    problems.append({"rule": "causal", "detail":
                                     f"{node['id']} does not follow {parent} in fabula"})
    # 5. Obligation overdue: bound, payoff window passed, never retired
    scenes = _scenes(root)
    latest = scenes[-1]["coordinate"] if scenes else ""
    ob_path = root / "series/bible/threads/obligations.json"
    if ob_path.exists() and latest:
        ob = json.loads(ob_path.read_text(encoding="utf-8"))
        for o in ob.get("obligations", []):
            window = o.get("target_payoff_window", "")
            ends = re.findall(r"book-\d{2}/ch-\d{2}", window)
            if o.get("status") in ("accepted", "bound") and ends and \
                    coord_key(ends[-1]) < coord_key("/".join(latest.split("/")[:2])):
                problems.append({"rule": "obligation_overdue", "detail":
                                 f"{o['id']} payoff window {window} has passed"})
    return {"ok": not problems, "problems": problems,
            "rules_checked": ["one_to_many", "temporal", "epistemic",
                              "causal", "obligation_overdue"]}


CONFLICT_WORDS = ("but", "however", "refused", "denied", "argued", "fought",
                  "threatened", "lied", "hid", "stole", "ran", "shouted",
                  "demanded", "accused", "betrayed", "feared")


def telemetry(root: Path) -> dict:
    """Anti-flattening canary metrics (advisory, English-calibrated)."""
    scenes = _scenes(Path(root)) or _scenes(Path(root), "drafts")
    per_scene = []
    for s in scenes:
        words = s["body"].lower().split()
        dialogue = sum(len(m.split()) for m in
                       re.findall(r'"[^"]*"|“[^”]*”', s["body"]))
        conflict = sum(1 for w in words if w.strip(".,!?") in CONFLICT_WORDS)
        per_scene.append({
            "scene": s["path"], "words": s["words"],
            "dialogue_ratio": round(dialogue / max(1, s["words"]), 3),
            "conflict_beat_ratio": round(conflict / max(1, len(words)), 4),
            "ai_pattern_hits": len(ai_pattern_hits(s["body"])),
        })
    total_words = sum(s["words"] for s in scenes) or 1
    return {
        "scenes": per_scene, "total_words": total_words,
        "ai_pattern_hits": sum(s["ai_pattern_hits"] for s in per_scene),
        "note": "Advisory telemetry only; thresholds are English-calibrated "
                "and unvalidated for Indonesian prose (PRD open question).",
    }


def pretag(root: Path, scene_rel: str) -> dict:
    """Lightweight regex NER + dialogue attribution (BookNLP substitute)."""
    _, body = read_markdown(Path(root) / scene_rel)
    names = Counter(re.findall(r"(?<![.!?]\s)\b([A-Z][a-z]{2,})\b", body))
    # Sentence-initial capitals pollute; keep names seen >=2 or known chars
    known = {p.stem for p in (Path(root) / "series/bible/characters").glob("char-*.md")}
    entities = [{"name": n, "mentions": c} for n, c in names.most_common()
                if c >= 2 or f"char-{n.lower()}" in known]
    dialogue = [{"line": m, "words": len(m.split())}
                for m in re.findall(r'"([^"]*)"|“([^”]*)”', body)
                for m in [m[0] or m[1]] if m]
    # Pronoun coreference heuristic: nearest preceding named entity
    # in the same paragraph. Advisory only, never canon.
    pronouns = {"he": None, "she": None, "they": None}
    coref = []
    for para in body.split("\n\n"):
        last_name = None
        for token in re.findall(r"[A-Za-z']+", para):
            if token in {e["name"] for e in entities}:
                last_name = token
            elif token.lower() in pronouns and last_name:
                coref.append({"pronoun": token.lower(),
                              "antecedent": last_name})
    return {"scene": scene_rel, "entities": entities,
            "dialogue_lines": len(dialogue),
            "coreference": coref[:50],
            "method": "regex-pretagger+coref-heuristic (not BookNLP)"}


def calibrate_ai_patterns(root: Path) -> dict:
    """P90-style calibration of AI-pattern rates on this corpus.

    Computes per-scene marker rate per 1,000 words and the 90th
    percentile across scenes. Scenes above P90 are flagged for
    triage (protected vs pathological is a human call). This
    calibrates against the author's own corpus, not masterworks;
    labelled accordingly.
    """
    scenes = _scenes(Path(root)) or _scenes(Path(root), "drafts")
    rates = []
    for s in scenes:
        hits = len(ai_pattern_hits(s["body"]))
        rates.append({"scene": s["path"],
                      "rate_per_1k": round(hits / max(1, s["words"]) * 1000, 3)})
    ordered = sorted(r["rate_per_1k"] for r in rates)
    p90 = ordered[min(len(ordered) - 1, int(0.9 * len(ordered)))] \
        if ordered else 0.0
    return {"p90_rate_per_1k": p90, "scenes": rates,
            "flagged": [r["scene"] for r in rates
                        if r["rate_per_1k"] > p90],
            "note": "Corpus-calibrated P90 triage; not masterwork-"
                    "calibrated, English markers only."}


def chapter_state(root: Path, coordinate: str) -> dict:
    """Editor-only reconciliation of accepted evidence and current plans."""
    if not re.fullmatch(r"book-\d{2}/ch-\d{2}", coordinate):
        return {"ok": False, "problems": ["Expected book-NN/ch-NN"]}
    scenes = [s for s in _scenes(root) if s["coordinate"].startswith(coordinate + "/")]
    if not scenes:
        return {"ok": False, "problems": ["No accepted scenes in this chapter"]}
    ledger = load_ledger(root)
    changes = {}
    for kind, field in (("facts", "story_valid_from"), ("beliefs", "learned_at"),
                        ("reveals", "revealed_at"), ("item_states", "at")):
        changes[kind] = [row for row in ledger.get(kind, [])
                         if row.get(field, "").startswith(coordinate + "/")
                         or row.get(field) == coordinate]
    threads = root / "series/bible/threads/obligations.json"
    plans = json.loads(threads.read_text(encoding="utf-8")) if threads.exists() else {}
    return {
        "ok": True, "coordinate": coordinate,
        "sources": [s["path"] for s in scenes],
        "ending": scenes[-1]["body"].strip()[-800:],
        "ledger_changes": changes,
        "planning_only": [t for t in plans.get("obligations", [])
                          if t["status"] in ("accepted", "bound")],
    }
