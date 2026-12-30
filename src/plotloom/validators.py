"""Deep per-skill validators (SKL-001..SKL-012).

Each returns {"skill", "ok", "problems", "warnings", "metrics"}.
Deterministic only: schema, structure, counts, cross-references.
Literary judgment stays with the agent/human; these gates catch
what can be checked without pretending to grade prose quality.
"""
from __future__ import annotations

import json
import re
import statistics
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from .editorial import check_line_edit
from .frontmatter import estimate_tokens, read_markdown
from .indexer import coord_key
from .lint import ai_pattern_hits
from .schemas import SCHEMAS

PLACEHOLDERS = ("replace me", "replace with", "todo", "tbd", "lorem")
GROUNDING_BEATS = ("baseline", "attachment")
CONFLICT_OPENING_BEATS = ("inciting", "escalation", "climax")
_CH01_SC01_RE = re.compile(r"^book-\d+/ch-01/sc-01(?:-[a-z0-9-]+)?$")
_CH01_OPENING_RE = re.compile(r"^book-\d+/ch-01(?:/sc-01(?:-[a-z0-9-]+)?)?$")


def _has_valid_waiver(data):
    waiver = (data or {}).get("opening_waiver")
    return (isinstance(waiver, dict)
            and isinstance(waiver.get("approved_by"), str)
            and bool(waiver["approved_by"].strip())
            and isinstance(waiver.get("reason"), str)
            and bool(waiver["reason"].strip()))


def _result(skill, problems, warnings=None, metrics=None):
    return {"skill": skill, "ok": not problems, "problems": problems,
            "warnings": warnings or [], "metrics": metrics or {}}


def _load(path: Path):
    text = Path(path).read_text(encoding="utf-8")
    if Path(path).suffix == ".json":
        return json.loads(text), text
    if Path(path).suffix in (".yaml", ".yml"):
        return yaml.safe_load(text) or {}, text
    fm, body = read_markdown(Path(path))
    return fm, body


def _schema_problems(schema_name, data):
    v = Draft202012Validator(SCHEMAS[schema_name])
    return [f"schema {schema_name} at {'.'.join(map(str, e.path)) or '(root)'}: {e.message}"
            for e in sorted(v.iter_errors(data), key=lambda e: list(e.path))]


def _placeholder_problems(data, fields):
    out = []
    for f in fields:
        val = str(data.get(f, "")).lower()
        if any(p in val for p in PLACEHOLDERS):
            out.append(f"{f} is still a placeholder")
    return out


# SKL-001 -----------------------------------------------------------------
def validate_premise(path):
    """SKL-001 gate: premise contract completeness."""
    data, _ = _load(path)
    problems = _schema_problems("premise-contract", data)
    problems += _placeholder_problems(data, ["logline", "central_conflict"])
    warnings = []
    words = len(str(data.get("logline", "")).split())
    if words and not 8 <= words <= 60:
        warnings.append(f"logline is {words} words; aim for 8-60")
    if data.get("want") and data.get("want") == data.get("need"):
        warnings.append("want == need: no internal arc tension")
    return _result("SKL-001", problems, warnings,
                   {"logline_words": words, "target_words": data.get("target_words")})


# SKL-002 -----------------------------------------------------------------
def validate_character(path):
    """SKL-002 gate: character sheet completeness."""
    fm, body = _load(path)
    problems = _schema_problems("character", fm)
    psych = fm.get("psych_engine", {}) or {}
    for field in ("wound", "lie", "want", "need"):
        if psych.get(field) and len(str(psych[field]).split()) < 3:
            problems.append(f"psych_engine.{field} too thin to act on")
    if psych.get("want") and psych.get("want") == psych.get("need"):
        problems.append("want == need: character has no internal contradiction")
    hexaco = psych.get("hexaco_dist", {}) or {}
    for trait, pair in hexaco.items():
        if trait not in "HEXACO" or len(trait) != 1:
            problems.append(f"unknown HEXACO trait {trait!r}")
        elif not (isinstance(pair, (list, tuple)) and len(pair) == 2
                  and all(isinstance(x, (int, float)) and 0 <= x <= 1 for x in pair)):
            problems.append(f"hexaco_dist.{trait} must be [mean, sd] within 0-1")
    if hexaco and set(hexaco) != set("HEXACO"):
        problems.append(f"hexaco_dist incomplete: has {sorted(hexaco)}")
    if not psych.get("caps_rules"):
        problems.append("no CAPS if-then rules: behavior is not predictable")
    if not psych.get("voice_register"):
        problems.append("no voice_register: dialogue will drift generic")
    if not psych.get("prohibitions"):
        problems.append("no prohibitions: nothing stops out-of-character lines")
    if fm.get("status") == "canon" and not fm.get("sources"):
        problems.append("canon character without sources citation")
    warnings = []
    if len(body.split()) < 40:
        warnings.append("character body under 40 words; sheet is mostly frontmatter")
    return _result("SKL-002", problems, warnings,
                   {"caps_rules": len(psych.get("caps_rules", [])),
                    "epistemic_entries": len(fm.get("epistemic_ledger", []))})


# SKL-003 -----------------------------------------------------------------
def validate_world(path):
    """SKL-003 gate: world invariants budget and rule costs."""
    data, text = _load(path)
    problems = _schema_problems("world-invariants", data)
    tokens = estimate_tokens(text)
    if tokens > 1500:
        problems.append(f"world invariants ~{tokens} tokens > 1,500 budget")
    seen = set()
    for inv in data.get("invariants", []):
        if inv.get("id") in seen:
            problems.append(f"duplicate invariant id {inv.get('id')}")
        seen.add(inv.get("id"))
        for field in ("cost", "failure_mode"):
            if not inv.get(field):
                problems.append(f"{inv.get('id')}: no {field} (Sanderson: "
                                "a rule without a cost is decoration)")
        problems += [f"{inv.get('id')}: {p}" for p in
                     _placeholder_problems(inv, ["rule", "cost", "failure_mode"])]
    return _result("SKL-003", problems, [], {"estimated_tokens": tokens,
                                              "invariants": len(seen)})


# SKL-004 -----------------------------------------------------------------
def validate_plot(path, obligations_path=None):
    """SKL-004 gate: plot DAG, obligations, reachability."""
    data, _ = _load(path)
    problems = _schema_problems("plot-graph", data)
    nodes = {n["id"]: n for n in data.get("nodes", []) if "id" in n}
    if not nodes:
        problems.append("plot graph has no nodes")
    orders = [n.get("syuzhet_order") for n in nodes.values()]
    if len(set(orders)) != len(orders):
        problems.append("syuzhet_order values are not unique")
    for node in nodes.values():
        for parent in node.get("causal_parents", []):
            if parent not in nodes:
                problems.append(f"{node['id']}: unknown causal parent {parent}")
            elif nodes[parent]["fabula_time"] >= node["fabula_time"]:
                problems.append(f"{node['id']}: causal parent {parent} does not "
                                "precede it in fabula time")
    # Reachability from roots (nodes without parents)
    children = {k: [] for k in nodes}
    for node in nodes.values():
        for parent in node.get("causal_parents", []):
            if parent in children:
                children[parent].append(node["id"])
    roots = [k for k, n in nodes.items() if not n.get("causal_parents")]
    reached, stack = set(), list(roots)
    while stack:
        cur = stack.pop()
        if cur not in reached:
            reached.add(cur)
            stack += children[cur]
    for orphan in sorted(set(nodes) - reached):
        problems.append(f"{orphan}: unreachable from any root node (cycle?)")
    ordered = sorted(
        (n for n in nodes.values() if isinstance(n.get("syuzhet_order"), int)),
        key=lambda n: n["syuzhet_order"],
    )
    if ordered and not _has_valid_waiver(data):
        first = ordered[0]
        if first.get("kind") in CONFLICT_OPENING_BEATS:
            problems.append(
                f"opening grounding missing: earliest node {first['id']} "
                f"(syuzhet_order {first['syuzhet_order']}) has kind "
                f"{first.get('kind')!r}; add a baseline/attachment node before "
                f"conflict or record an explicit author opening_waiver "
                f"(never agent convenience)")
        inciting_nodes = [n for n in ordered if n.get("kind") == "inciting"]
        if inciting_nodes:
            first_inciting = inciting_nodes[0]
            preceding = [n for n in ordered
                         if n["syuzhet_order"] < first_inciting["syuzhet_order"]]
            if not any(n.get("kind") in GROUNDING_BEATS for n in preceding):
                problems.append(
                    f"opening grounding missing: no baseline/attachment node "
                    f"precedes first inciting node {first_inciting['id']} "
                    f"(syuzhet_order {first_inciting['syuzhet_order']}); record "
                    f"an explicit author opening_waiver to bypass "
                    f"(never agent convenience)")
    warnings = []
    if obligations_path and Path(obligations_path).exists():
        ob, _ = _load(obligations_path)
        problems += _schema_problems("obligations", ob)
        active = [o for o in ob.get("obligations", [])
                  if o.get("status") in ("accepted", "bound")]
        if len(active) > 4:
            problems.append(f"{len(active)} active obligations > cap 4 per arc")
        for o in active:
            if not o.get("target_payoff_window"):
                warnings.append(f"{o['id']}: active obligation with no payoff window")
    return _result("SKL-004", problems, warnings,
                   {"nodes": len(nodes), "roots": len(roots)})


# SKL-005 -----------------------------------------------------------------
def _paragraphs(body):
    return [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()
            and not p.strip().startswith("#")]


def physical_sequence_problems(sequence):
    """Check the planned state transitions independently of the prose."""
    state = dict(sequence["entry"])
    problems = []
    for index, step in enumerate(sequence["steps"], 1):
        for key, expected in step.get("requires", {}).items():
            if state.get(key) != expected:
                problems.append(f"physical step {index} requires {key} = {expected!r}, "
                                f"found {state.get(key)!r}")
        for key in step.get("preserves", []):
            if key not in state:
                problems.append(f"physical step {index} preserves unknown state {key!r}")
            elif key in step["sets"] and step["sets"][key] != state[key]:
                problems.append(f"physical step {index} changes preserved state {key!r}")
        state.update(step["sets"])
    for key, expected in sequence["exit"].items():
        if state.get(key) != expected:
            problems.append(f"physical exit requires {key} = {expected!r}, "
                            f"found {state.get(key)!r}")
    return problems


def scene_word_bounds(target: int) -> tuple[int, int]:
    """Inclusive whole-word bounds for the scene's ±15% tolerance."""
    return (85 * target + 99) // 100, (115 * target) // 100


def validate_scene(path, spec_path=None, withheld_statements=None):
    """SKL-005 gate: scene spec compliance and leak check."""
    fm, body = _load(path)
    problems, warnings = [], []
    paras = _paragraphs(body)
    words = len(body.split())
    skill_headings = set(re.findall(
        r"(?m)^## (When to use|Inputs|Procedure|Outputs|Gates|Invariants)\s*$",
        body,
    ))
    if len(skill_headings) >= 3 and ".harness/scene_queue.json" in body:
        problems.append("writer result contains Plotloom skill instructions")
    spec = {}
    if spec_path:
        spec, _ = _load(spec_path)
        problems += _schema_problems("scene-spec", spec)
        if not problems and "physical_sequence" in spec:
            sequence = spec["physical_sequence"]
            problems.extend(physical_sequence_problems(sequence))
            numbered = [re.fullmatch(r"\d+[.)]\s+(.+)", line.strip())
                        for line in body.splitlines() if line.strip()]
            if numbered and all(numbered):
                attempts = [match[1].strip().casefold() for match in numbered]
                actions = [step["action"].strip().casefold() for step in sequence["steps"]]
                if attempts == actions:
                    problems.append("writer result copies the numbered physical sequence")
        coord = str(spec.get("coordinate") or "")
        beat_type = spec.get("beat_type")
        if (_CH01_SC01_RE.match(coord)
                and beat_type in CONFLICT_OPENING_BEATS
                and not _has_valid_waiver(spec)):
            problems.append(
                f"opening grounding missing: {coord} has beat_type "
                f"{beat_type!r} without an author-approved opening_waiver; "
                f"open with baseline/attachment before major conflict "
                f"(waiver is the author's explicit choice, never agent convenience)")
        # Baseline/attachment scenes are exempt from any change-or-cut reading:
        # their job is reader attachment to ordinary life.
        target = spec.get("target_words")
        if type(target) is int and target > 0:
            minimum, maximum = scene_word_bounds(target)
            if not minimum <= words <= maximum:
                problems.append(f"scene is {words} words, outside +/-15% of "
                                f"target {target}")
        for fact_id in spec.get("withheld_fact_ids", []):
            if fact_id in body:
                problems.append(f"withheld fact id leaked into prose: {fact_id}")
    for statement in withheld_statements or []:
        # Leak = most content words of the secret co-occur inside a
        # 50-word window. Topic words scattered across a chapter
        # (harbor, ledger, clerk) are not a reveal; the relation is.
        content = set(re.findall(r"[a-z]{4,}", statement.lower()))
        words_low = re.findall(r"[a-z']+", body.lower())
        need = max(2, len(content) - 1)
        leaked = any(
            len(content & set(words_low[i:i + 50])) >= need
            for i in range(max(1, len(words_low) - 49)))
        if content and leaked:
            problems.append(f"withheld fact appears revealed: {statement!r}")
    for i, para in enumerate(paras):
        if len(para.split()) > 120:
            warnings.append(f"paragraph {i + 1} is {len(para.split())} words. "
                            "Review focus and pacing before deciding whether to split.")
    dialogue_words = sum(len(m.split()) for m in re.findall(r'"[^"]*"|“[^”]*”', body))
    ratio = dialogue_words / words if words else 0
    flags = spec.get("craft_flags", {}) or {}
    if flags.get("dialogue_dominant") and ratio < 0.25:
        problems.append(f"dialogue_dominant scene but dialogue ratio {ratio:.0%} < 25%")
    return _result("SKL-005", problems, warnings,
                   {"words": words, "paragraphs": len(paras),
                    "dialogue_ratio": round(ratio, 3)})


# SKL-006 -----------------------------------------------------------------
def validate_dialogue(path):
    """SKL-006 gate: dialogue ratio and beat anchoring."""
    _, body = _load(path)
    lines = re.findall(r'"([^"]*)"|“([^”]*)”', body)
    spoken = [a or b for a, b in lines]
    problems, warnings = [], []
    if len(spoken) < 4:
        warnings.append(f"Only {len(spoken)} quoted lines detected. Review the exchange in context.")
    on_the_nose = [s for s in spoken if re.search(
        r"\bas you know\b|\bI feel (?:very )?(?:sad|angry|happy|afraid)\b", s, re.I)]
    for s in on_the_nose:
        warnings.append(f"on-the-nose line: {s[:60]!r}")
    long_lines = [s for s in spoken if len(s.split()) > 60]
    for s in long_lines:
        warnings.append(f"speech over 60 words without a beat: {s[:60]!r}...")
    return _result("SKL-006", problems, warnings, {"dialogue_lines": len(spoken)})


# SKL-007 -----------------------------------------------------------------
EMOTION_LABELS = ("sad", "angry", "happy", "afraid", "nervous", "excited",
                  "devastated", "furious", "terrified", "joyful")
SENSORY = ("smell", "taste", "cold", "warm", "rough", "smooth", "loud",
           "quiet", "bright", "dark", "wet", "dry", "sharp", "soft",
           "salt", "smoke", "iron", "wood", "rain", "wind")


def validate_emotion(path):
    """Report repeated vocabulary without prescribing a sensory quota."""
    _, body = _load(path)
    counts = _word_counts(body)
    warnings = [
        f"Review repetition of {word!r} ({counts[word]} uses). Keep intentional refrains."
        for word in (*EMOTION_LABELS, *SENSORY) if counts.get(word, 0) >= 4
    ]
    return _result("SKL-007", [], warnings, {
        "emotion_labels": sum(counts.get(word, 0) for word in EMOTION_LABELS),
        "sensory_anchors": sum(counts.get(word, 0) for word in SENSORY),
    })


# SKL-008 -----------------------------------------------------------------
def validate_prose(path):
    """SKL-008 gate: AI-pattern markers and rhythm."""
    _, body = _load(path)
    problems, warnings = [], []
    hits = ai_pattern_hits(body)
    for hit in hits:
        warnings.append(f"AI-pattern marker: {hit['match']!r}")
    sentences = [s for s in re.split(r"[.!?]+", body) if s.strip()]
    lengths = [len(s.split()) for s in sentences]
    if len(lengths) >= 8:
        cv = statistics.pstdev(lengths) / statistics.mean(lengths)
        if cv < 0.35:
            warnings.append(f"sentence rhythm is flat (CV {cv:.2f} < 0.35)")
    else:
        cv = None
    repeated = [w for w, c in _word_counts(body).items() if c >= 12 and len(w) > 5]
    for w in repeated:
        warnings.append(f"word {w!r} repeated { _word_counts(body)[w] } times")
    return _result("SKL-008", problems, warnings,
                   {"ai_pattern_hits": len(hits),
                    "sentence_cv": round(cv, 3) if cv is not None else None})


def _word_counts(text):
    counts = {}
    for w in re.findall(r"[a-z']+", text.lower()):
        counts[w] = counts.get(w, 0) + 1
    return counts


# SKL-009 -----------------------------------------------------------------
def validate_continuity(path):
    """path = state-ledger.json"""
    data, _ = _load(path)
    problems = _schema_problems("state-ledger", data)
    facts = {f["fact_id"]: f for f in data.get("facts", [])}
    for b in data.get("beliefs", []):
        fact = facts.get(b["fact_id"])
        if not fact:
            problems.append(f"belief references unknown fact {b['fact_id']}")
            continue
        if b.get("learned_at") and b["status"] == "knows" and \
                coord_key(b["learned_at"]) < coord_key(fact["story_valid_from"]):
            problems.append(f"{b['char_id']} knows {b['fact_id']} at "
                            f"{b['learned_at']} before it is true "
                            f"({fact['story_valid_from']})")
    for r in data.get("reveals", []):
        if r["fact_id"] not in facts:
            problems.append(f"reveal references unknown fact {r['fact_id']}")
    seen_items = {}
    for s in sorted(data.get("item_states", []), key=lambda x: coord_key(x["at"])):
        prev = seen_items.get(s["item_id"])
        if prev and prev["at"] == s["at"] and prev["state"] != s["state"]:
            problems.append(f"item {s['item_id']} has two states at {s['at']}")
        seen_items[s["item_id"]] = s
    return _result("SKL-009", problems, [],
                   {"facts": len(facts), "beliefs": len(data.get("beliefs", [])),
                    "reveals": len(data.get("reveals", []))})


# SKL-010 -----------------------------------------------------------------
def validate_evaluation(path):
    """path = editorial_issues.jsonl"""
    problems, warnings, issues = [], [], []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            issue = json.loads(line)
        except json.JSONDecodeError as e:
            problems.append(f"line {n}: invalid JSON: {e}")
            continue
        issues.append(issue)
        problems += [f"line {n}: {p}" for p in
                     _schema_problems("editorial-issue", issue)]
    ids = {i.get("id") for i in issues}
    for issue in issues:
        root = issue.get("root_cause_id")
        if root and root not in ids and root != issue.get("id"):
            warnings.append(f"{issue.get('id')}: root_cause_id {root} not in tracker")
    return _result("SKL-010", problems, warnings, {"issues": len(issues)})


# SKL-011 -----------------------------------------------------------------
def validate_developmental(root, book="book-01"):
    """SKL-011 gate: structural freeze signoff integrity."""
    import hashlib
    root = Path(root)
    signoff = root / "books" / book / "planning/structural-signoff.json"
    if not signoff.exists():
        return _result("SKL-011", ["no structural-signoff.json: freeze not signed"])
    data = json.loads(signoff.read_text(encoding="utf-8"))
    problems = []
    if not data.get("structure_locked"):
        problems.append("structure_locked is not true")
    for rel, expected in (data.get("scene_hashes") or {}).items():
        scene = root / rel
        if not scene.exists():
            problems.append(f"signed scene missing: {rel}")
        elif hashlib.sha256(scene.read_bytes()).hexdigest() != expected:
            problems.append(f"scene changed after freeze: {rel}")
    if not data.get("scene_hashes"):
        problems.append("signoff carries no scene hashes; freeze is unverifiable")
    return _result("SKL-011", problems, [],
                   {"scenes": len(data.get("scene_hashes") or {})})


# SKL-012 -----------------------------------------------------------------
def validate_line_edit(root, before_path, after_path, stet_spans=None):
    """SKL-012 gate: minimal-diff line edit checks."""
    before = Path(before_path).read_text(encoding="utf-8")
    after = Path(after_path).read_text(encoding="utf-8")
    gate = check_line_edit(Path(root), before, after, stet_spans or [])
    return _result("SKL-012", gate["problems"], [],
                   {"churn": gate["churn"], "max_churn": gate["max_churn"]})


VALIDATORS = {
    "SKL-001": lambda ws, p, kw: validate_premise(p),
    "SKL-002": lambda ws, p, kw: validate_character(p),
    "SKL-003": lambda ws, p, kw: validate_world(p),
    "SKL-004": lambda ws, p, kw: validate_plot(
        p, kw.get("obligations") or
        (Path(ws) / "series/bible/threads/obligations.json" if ws else None)),
    "SKL-005": lambda ws, p, kw: validate_scene(p, kw.get("spec")),
    "SKL-006": lambda ws, p, kw: validate_dialogue(p),
    "SKL-007": lambda ws, p, kw: validate_emotion(p),
    "SKL-008": lambda ws, p, kw: validate_prose(p),
    "SKL-009": lambda ws, p, kw: validate_continuity(p),
    "SKL-010": lambda ws, p, kw: validate_evaluation(p),
    "SKL-011": lambda ws, p, kw: validate_developmental(ws or p),
    "SKL-012": lambda ws, p, kw: validate_line_edit(ws, kw["before"], p),
}

SKILL_NAME_TO_ID = {
    "story-ideation": "SKL-001", "character-engineering": "SKL-002",
    "worldbuilding": "SKL-003", "plot-architecture": "SKL-004",
    "scene-writing": "SKL-005", "dialogue-subtext": "SKL-006",
    "emotional-storytelling": "SKL-007", "prose-composition": "SKL-008",
    "continuity-management": "SKL-009", "manuscript-evaluation": "SKL-010",
    "developmental-editing": "SKL-011", "line-editing": "SKL-012",
}


# SKL-013..018 -------------------------------------------------------------
def validate_positioning(path):
    """SKL-013 gate: positioning brief, no bestseller claims."""
    data, _ = _load(path)
    problems = _schema_problems("positioning-brief", data)
    if not data.get("bisac"):
        problems.append("no BISAC categories: positioning is untestable")
    if not data.get("comp_titles"):
        problems.append("no comp titles")
    if any("bestseller" in str(v).lower() and "%" in str(v)
           for v in data.values()):
        problems.append("bestseller probability claim refused (R17)")
    return _result("SKL-013", problems, [],
                   {"persona_cluster": data.get("persona_cluster")})


def validate_syuzhet(path):
    """path = state-ledger.json; reveal order sanity."""
    data, _ = _load(path)
    problems = []
    facts = {f["fact_id"]: f for f in data.get("facts", [])}
    for r in data.get("reveals", []):
        fact = facts.get(r["fact_id"])
        if not fact:
            problems.append(f"reveal of unknown fact {r['fact_id']}")
        elif coord_key(r["revealed_at"]) < coord_key(fact["story_valid_from"]):
            problems.append(f"{r['fact_id']} revealed before it is true")
    return _result("SKL-014", problems, [],
                   {"reveals": len(data.get("reveals", []))})


def validate_copyedit(path):
    """SKL-015 gate: mechanical copyedit checks."""
    _, body = _load(path)
    problems, warnings = [], []
    for pattern, label in [(r"  +", "double space"), (r"\s,|\s\.", "space before punctuation"),
                           (r"\b(\w+) \1\b", "repeated word")]:
        hits = re.findall(pattern, body, re.IGNORECASE)
        if hits:
            warnings.append(f"{label}: {len(hits)} occurrence(s)")
    quotes = body.count('"')
    if quotes % 2:
        problems.append("unbalanced double quotes")
    return _result("SKL-015", problems, warnings, {})


def validate_hooks(path, spec_path=None):
    """SKL-016 structural gate with a prompt for editorial ending review."""
    _, body = _load(path)
    paras = _paragraphs(body)
    problems, warnings = [], []
    spec = {}
    if spec_path:
        spec, _ = _load(spec_path)
        problems += _schema_problems("scene-spec", spec)
        coord = str(spec.get("coordinate") or "")
        beat_type = spec.get("beat_type")
        if (_CH01_OPENING_RE.match(coord)
                and beat_type in CONFLICT_OPENING_BEATS
                and not _has_valid_waiver(spec)):
            problems.append(
                f"opening grounding missing: chapter-1 opening {coord} has "
                f"beat_type {beat_type!r} without an author-approved "
                f"opening_waiver (waiver is the author's explicit choice, "
                f"never agent convenience)")
    if not paras:
        problems.append("empty chapter")
        return _result("SKL-016", problems, warnings)
    flags = spec.get("craft_flags", {}) or {}
    if spec.get("story_end") is True:
        warnings.append("Review the final impression and the payoff of the central promise")
    elif flags.get("serial"):
        warnings.append("Review the serial ending for an evidenced reason to read on")
    return _result("SKL-016", problems, warnings,
                   {"ending_words": len(paras[-1].split()),
                    "serial": bool(flags.get("serial"))})


def validate_ensemble(path):
    """SKL-017 gate: writers-room proposal shape."""
    data, _ = _load(path)
    problems = []
    proposals_list = data.get("proposals", [])
    if not proposals_list:
        problems.append("no ensemble proposals")
    for p in proposals_list:
        if not re.match(r"^char-[a-z0-9-]+$", p.get("char_id", "")):
            problems.append(f"bad char_id {p.get('char_id')!r}")
        if len(str(p.get("action", "")).split()) > 80:
            problems.append("proposal is prose, not an action intention; "
                            "single-writer rule at risk")
    return _result("SKL-017", problems, [], {"proposals": len(proposals_list)})


def validate_retcon(root, entity_id=None):
    """SKL-018 gate: retcon blast radius via dependencies."""
    from .indexer import staleness
    if not entity_id:
        return _result("SKL-018", ["entity_id required for blast radius"])
    dependents = staleness(Path(root), entity_id)
    return _result("SKL-018", [], [],
                   {"entity": entity_id, "blast_radius": dependents,
                    "dependents": len(dependents)})


VALIDATORS.update({
    "SKL-013": lambda ws, p, kw: validate_positioning(p),
    "SKL-014": lambda ws, p, kw: validate_syuzhet(p),
    "SKL-015": lambda ws, p, kw: validate_copyedit(p),
    "SKL-016": lambda ws, p, kw: validate_hooks(p, kw.get("spec")),
    "SKL-017": lambda ws, p, kw: validate_ensemble(p),
    "SKL-018": lambda ws, p, kw: validate_retcon(ws, kw.get("entity")),
})
SKILL_NAME_TO_ID.update({
    "genre-positioning-and-tropes": "SKL-013",
    "epistemic-syuzhet-scheduler": "SKL-014",
    "copyediting-and-proofreading": "SKL-015",
    "retention-and-hook-auditor": "SKL-016",
    "writers-room-ensemble": "SKL-017",
    "series-recap-and-retcon": "SKL-018",
})
