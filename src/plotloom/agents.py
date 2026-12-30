"""Agentic-first delegation layer.

Primary runtime model: the host agent (Claude Code, Hermes, Codex,
Muse, agy) is the Chief Author. It does not write every scene or
critique itself; it delegates bounded packets to isolated subagents
(scene writer, three critics, consolidator, editors) and runs the
deterministic gates on whatever they return.

`make_packet` builds a self-contained delegation packet for a role.
`ingest_result` validates a subagent's returned JSON through exactly
the deterministic gates, then stages
proposals / tracker entries / draft revisions. Subagents never write
canon, never see each other's critiques, and the writer is singular.

The direct-API modules (consolidator/critic/revision/forecast) remain
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import yaml

from . import proposals
from .consolidator import _apply, _validate_ops, slice_ledger_for_scene
from .context import assemble, previous_scene_tail
from .craft import CONTINUATION, DRAFTING_STEPS, EDITORIAL_REVIEW, ENDING_REVIEW, STORY_END
from .critic import CRITICS, blind
from .editorial import MAX_CHURN, MAX_REVISIONS, check_line_edit
from .epistemic import load_ledger
from .frontmatter import read_markdown
from .indexer import book_of, coordinate_of
from .revision import _set_entry, queue_entry
from .validators import (
    _schema_problems, physical_sequence_problems, scene_word_bounds, validate_continuity,
)

ROLES = {
    "scene-writer": {
        "skills": ["scene-writing", "dialogue-subtext", "emotional-storytelling"],
        "description": "Drafts or revises one scene in a single unified pass "
                       "from a bounded POV context pack. Single writer only.",
        "tools": ["Read", "Write"],
        "output": {"part0": "unconstrained Markdown prose (raw .md, "
                            "no JSON wrapper)",
                   "part1": "optional SceneDelta JSON extracted at "
                            "T<=0.1 by consolidator"},
    },
    "plot-critic": {
        "skills": ["manuscript-evaluation"],
        "description": "Isolated plot/arc critic. Reports evidenced issues, "
                       "never edits prose, never sees other critics.",
        "tools": ["Read"],
        "output": {"issues": [{"severity": "blocker|major|minor|note",
                               "category": "<short>", "location": "<where>",
                               "evidence": "<verbatim quote>"}]},
    },
    "continuity-auditor": {
        "skills": ["continuity-management", "manuscript-evaluation"],
        "description": "Isolated continuity critic against supplied facts. "
                       "A character lying is not a contradiction.",
        "tools": ["Read"],
        "output": {"issues": [{"severity": "blocker|major|minor|note",
                               "category": "<short>", "location": "<where>",
                               "evidence": "<verbatim quote>"}]},
    },
    "voice-critic": {
        "skills": ["manuscript-evaluation", "prose-composition"],
        "description": "Isolated voice/line critic. Reports, never rewrites.",
        "tools": ["Read"],
        "output": {"issues": [{"severity": "blocker|major|minor|note",
                               "category": "<short>", "location": "<where>",
                               "evidence": "<verbatim quote>"}]},
    },
    "consolidator": {
        "skills": ["continuity-management"],
        "description": "Extracts fact operations from a finished scene. "
                       "Proposes only; canon promotion is human-gated.",
        "tools": ["Read"],
        "output": {"operations": [{"op": "ADD|UPDATE|DELETE|NOOP",
                                   "kind": "fact|belief|reveal|item",
                                   "fact_id": "fact-<slug>",
                                   "source_chunk_id": "<scene path>#c000"}]},
    },
    "developmental-editor": {
        "skills": ["developmental-editing"],
        "description": "Macro structural proposals (move/merge/delete/split) "
                       "before STRUCTURAL_FREEZE. No sentence polish.",
        "tools": ["Read"],
        "output": {"proposals": [{"op": "MOVE_SCENE|MERGE_SCENES|DELETE_SCENE|SPLIT_CHAPTER",
                                  "target": "<coordinate>", "rationale": "<why>"}]},
    },
    "line-editor": {
        "skills": ["line-editing"],
        "description": "Minimal-diff line edits after STRUCTURAL_FREEZE. "
                       "Blocked until structure_locked is true.",
        "tools": ["Read"],
        "output": {"variants": [{"issue_id": "iss-...",
                                 "variant_id": "v1_tight",
                                 "paragraph_index": 0,
                                 "search_anchor": "<verbatim substring>",
                                 "replace_block": "<minimal replacement>",
                                 "rationale": "<why>"}],
                   "developmental_escalation": None},
    },
}

FORBIDDEN = ["series/locked/**", "craft/**", "books/*/raw/**",
             "series/bible/** (canon changes go through proposals)"]


def render_agent_md(role: str) -> str:
    """Render a .claude/agents/<role>.md subagent definition."""
    spec = ROLES[role]
    return f"""---
name: {role}
description: {spec['description']}
tools: {', '.join(spec['tools'])}
model: inherit
---

You are the Plotloom {role} subagent. You receive one bounded packet
from the Chief Author and return only the output contract in it.
{"Return unconstrained Markdown prose (Part 0), never a JSON wrapper; a SceneDelta (Part 1) is extracted separately at low temperature." if role == "scene-writer" else "Return strict JSON matching the output contract; never full-passage prose rewrites." if role == "line-editor" else "Return strict JSON matching the output contract."}

Rules that never bend:
- Load at most these skills: {', '.join(spec['skills'])}.
- Never write to: {'; '.join(FORBIDDEN)}.
- Never invent facts outside your packet. If the packet is
  insufficient, say so in your output instead of guessing.
- Critics: you are isolated. Do not ask what other critics said.
- Writer: you are the single writer for this scene. One unified pass.
- Your output is validated deterministically and, for canon, staged
  for human approval. Proposing is your job; promoting is not.
"""


def make_packet(root: Path, role: str, scene_rel: str,
                spec_rel: str | None = None,
                problems: list | dict | None = None) -> dict:
    """Build a bounded, self-contained delegation packet for a role."""
    if role not in ROLES:
        raise ValueError(f"unknown role {role}; choose from {sorted(ROLES)}")
    root = Path(root)
    scene_path = root / scene_rel
    coordinate = "/".join(coordinate_of(scene_rel).split("/")[:2])
    packet = {
        "role": role,
        "scene": scene_rel,
        "coordinate": coordinate,
        "skills": ROLES[role]["skills"][:3],
        "forbidden_paths": FORBIDDEN,
        "output_contract": ROLES[role]["output"],
        "ingest_command": f"plotloom ingest . {role} {scene_rel} <result.json>",
    }
    spec = {}
    if spec_rel and role in ("scene-writer", "plot-critic", "voice-critic", "continuity-auditor"):
        spec = yaml.safe_load((root / spec_rel).read_text(encoding="utf-8")) or {}
    sequence = spec.get("physical_sequence")
    if "physical_sequence" in spec and role in ("scene-writer", "continuity-auditor"):
        problems_in_spec = _schema_problems("scene-spec", spec)
        if not problems_in_spec:
            problems_in_spec = physical_sequence_problems(sequence)
        if problems_in_spec:
            raise ValueError("; ".join(problems_in_spec))
    final = spec.get("story_end") is True
    if role == "scene-writer":
        packet["ingest_command"] = f"plotloom ingest . {role} {scene_rel} <result.md>"
        packet["drafting_steps"] = [*DRAFTING_STEPS, STORY_END if final else CONTINUATION]
        if sequence:
            state = dict(sequence["entry"])
            actions = []
            for step in sequence["steps"]:
                action = step["action"]
                retained = [f"{key} = {state[key]}" for key in step.get("preserves", [])]
                if retained:
                    action += f" Throughout this move, keep {', '.join(retained)}."
                actions.append(action)
                state.update(step["sets"])
            action_order = " → ".join(actions)
            packet["physical_sequence_instruction"] = (
                f"Private staging notes. Entry already established: "
                f"{json.dumps(sequence['entry'], ensure_ascii=False)}. "
                f"Action order: {action_order} "
                f"Check the final state: {json.dumps(sequence['exit'], ensure_ascii=False)}. "
                "Unchanged details need no extra action. Begin with the first new move. "
                "Write the scene as continuous prose in the requested voice and tense. "
                "Keep headings, lists, and staging notes out of the reply.")
        guidance = {}
        style_sheet = root / "craft/style-sheet.md"
        if style_sheet.is_file():
            guidance["style_sheet"] = style_sheet.read_text(encoding="utf-8").strip()
        voice_profile = root / "craft/voice-profile.json"
        if voice_profile.is_file():
            profile = json.loads(voice_profile.read_text(encoding="utf-8"))
            guidance["voice_anchors"] = profile.get("anchors", [])
        positioning = root / "craft/positioning-brief.json"
        if positioning.is_file():
            promise = json.loads(positioning.read_text(encoding="utf-8")).get("reader_promise")
            if isinstance(promise, str) and promise.strip():
                guidance["reader_promise"] = promise
        packet["author_craft"] = guidance
        pov = "char-protagonist"
        if spec_rel:
            pov = spec.get("pov_character_id", pov)
            packet["scene_spec"] = spec
        flags = spec.get("craft_flags", {}) or {}
        skills = ["scene-writing"]
        if flags.get("dialogue_dominant"):
            skills.append("dialogue-subtext")
        if flags.get("high_emotion"):
            skills.append("emotional-storytelling")
        packet["skills"] = skills[:3]
        ctx = assemble(root, pov, coordinate,
                       query=spec.get("context_query") or spec.get("goal", ""),
                       max_tokens=spec.get("context_tokens", 32000),
                       before_scene=coordinate_of(scene_rel))
        packet["user_turn_anchor"] = ctx.get("user_turn_anchor", "")
        packet["context_pack"] = ctx["context"]
        packet["context_meta"] = {k: ctx[k] for k in
                                  ("prefix_sha256", "estimated_tokens",
                                   "belief_facts")}
        draft_source = scene_path
        if problems is not None:
            brief = problems if isinstance(problems, dict) else {"issues": problems}
            issues = brief.get("issues")
            strengths = brief.get("strengths", [])
            if not isinstance(issues, list) or not _valid_strengths(strengths):
                raise ValueError("Expected an issues array or an object with issues and optional strengths")
            action = brief.get("action", "PATCH")
            if action not in ("PATCH", "REWRITE", "ROLLBACK"):
                raise ValueError("A revision requires PATCH, REWRITE or ROLLBACK")
            packet["revision_action"] = action
            if action == "ROLLBACK":
                source_round = brief.get("source_round")
                if type(source_round) is not int or not 0 <= source_round <= MAX_REVISIONS:
                    raise ValueError("ROLLBACK requires a valid source_round")
                draft_source = scene_path.with_name(f"{scene_path.stem}-round{source_round}.md")
                if not draft_source.is_file():
                    raise ValueError("Requested rollback draft is missing")
            if issues:
                packet["problems_to_fix"] = issues
            if strengths:
                packet["passages_to_preserve"] = strengths
        if draft_source.exists() and packet.get("revision_action") != "REWRITE":
            _, body = read_markdown(draft_source)
            packet["current_draft"] = body
        target = spec.get("target_words")
        if type(target) is int and target > 0:
            minimum, maximum = scene_word_bounds(target)
            existing_words = len(packet.get("current_draft", "").split())
            if existing_words and existing_words < minimum:
                packet["length_instruction"] = (
                    f"The draft has {existing_words} words. Deliver a complete revision "
                    f"of {minimum}–{maximum} words. Add at least {minimum - existing_words} "
                    "words within the existing scene. Develop the pressure before the "
                    "choice, a response to it, and the consequence. Keep the established "
                    "starting positions, action order, and ending. Count the full revision.")
            else:
                packet["length_instruction"] = (
                    f"Deliver {minimum}–{maximum} words. Develop the pressure, choice "
                    "and consequence in prose. Count the complete scene before returning it.")
        if sequence and problems is not None:
            packet["physical_revision_instruction"] = (
                "Check each reported continuity error against the staging. Replace the "
                "first contradictory sentence wherever it occurs, then follow the object "
                "or person forward. Remove any duplicate move or custody jump created by "
                "the repair. Return the complete revised scene in prose.")
    elif role in ("plot-critic", "continuity-auditor", "voice-critic"):
        _, body = read_markdown(scene_path)
        critic_key = {"plot-critic": "plot",
                      "continuity-auditor": "continuity",
                      "voice-critic": "voice"}[role]
        packet["mandate"] = CRITICS[critic_key]
        packet["scene_text_blinded"] = blind(body)
        if role in ("plot-critic", "voice-critic"):
            packet["mandate"] += " " + EDITORIAL_REVIEW
            if final:
                packet["mandate"] += " " + ENDING_REVIEW
            contract = packet["output_contract"]
            issue = {**contract["issues"][0], "reader_impact": "<likely effect>",
                     "revision_goal": "<desired effect>"}
            packet["output_contract"] = {
                "issues": [issue],
                "strengths": [{"evidence": "<verbatim quote>",
                               "effect": "<what to preserve and why>"}],
                "reader_response": ("<evidenced final impression>" if final else
                                    "<evidenced impression of what carries forward>"),
            }
        if role == "voice-critic":
            sheet = root / "craft/style-sheet.md"
            if sheet.is_file():
                packet["style_guidance"] = blind(
                    read_markdown(sheet)[1])
                packet["mandate"] += (
                    " Form a first impression from the scene, then use the "
                    "style guidance to distinguish intended choices from drift.")
        if role == "continuity-auditor":
            previous = previous_scene_tail(root, coordinate, 1, coordinate_of(scene_rel))
            if previous:
                packet["previous_scene_ending"] = blind(previous)
            if sequence:
                packet["physical_sequence"] = sequence
            packet["mandate"] += (
                " Compare the preceding ending with the first new action, allowing "
                "for an established time or location cut. Follow locations, access and "
                "object custody in reading order. For a required step missing from "
                "the draft, quote the nearest action and state which link is missing. "
                "An intention or offer does not establish a physical change.")
            sliced = slice_ledger_for_scene(root, scene_rel, coordinate)
            packet["known_facts"] = [
                {"fact_id": f["fact_id"], "statement": f["statement"]}
                for f in sliced.get("facts", [])]
    elif role == "consolidator":
        _, body = read_markdown(scene_path)
        packet["scene_text"] = body
        packet["existing_ledger"] = slice_ledger_for_scene(
            root, scene_rel, coordinate)
        packet["citation_rule"] = (
            f"Every operation's source_chunk_id must start with {scene_rel}")
    elif role in ("developmental-editor", "line-editor"):
        _, body = read_markdown(scene_path)
        packet["scene_text"] = body
        if role == "line-editor":
            from .editorial import structure_locked
            packet["structure_locked"] = structure_locked(
                root, book_of(scene_rel))
    return packet


def ingest_result(root: Path, role: str, scene_rel: str, result: dict) -> dict:
    """Validate + stage a subagent result through the deterministic gates."""
    root = Path(root)
    coordinate = "/".join(coordinate_of(scene_rel).split("/")[:2])
    if role == "consolidator":
        return _ingest_consolidator(root, scene_rel, coordinate, result)
    if role in ("plot-critic", "continuity-auditor", "voice-critic"):
        return _ingest_critic(root, role, scene_rel, result)
    if role == "scene-writer":
        if isinstance(result, str):
            result = {"prose": result}
        return _ingest_writer(root, role, scene_rel, coordinate, result)
    if role == "line-editor":
        return _ingest_line_editor(root, scene_rel, coordinate, result)
    if role == "developmental-editor":
        ops = result.get("proposals", [])
        valid = {"MOVE_SCENE", "MERGE_SCENES", "DELETE_SCENE", "SPLIT_CHAPTER"}
        problems = [f"unknown macro op {p.get('op')!r}" for p in ops
                    if p.get("op") not in valid]
        if problems:
            return {"ok": False, "problems": problems}
        staged = []
        for i, p in enumerate(ops):
            out = proposals.stage(root, {
                "id": f"prop-macro-{coordinate.replace('/', '-')}-{i}",
                "kind": "macro_op", "source_path": scene_rel,
                "target_path": scene_rel,
                "rationale": f"{p['op']} {p.get('target', '')}: {p.get('rationale', '')}",
                "citations": [scene_rel], "status": "pending"})
            staged.append(out.get("proposal"))
        return {"ok": True, "staged": staged}
    return {"ok": False, "problems": [f"unknown role {role}"]}


def _ingest_consolidator(root, scene_rel, coordinate, result):
    """Validate consolidator ops; stage canon proposal, never mutate canon."""
    ops = result.get("operations")
    if not isinstance(ops, list):
        return {"ok": False, "problems": ["result has no operations list"]}
    ledger = load_ledger(root)
    problems = _validate_ops(ops, ledger, scene_rel, coordinate)
    if problems:
        return {"ok": False, "problems": problems}
    merged = _apply(ledger, ops, coordinate)
    tmp = root / ".harness/proposals" / "merged-ledger-check.json"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(json.dumps(merged, indent=2), encoding="utf-8")
    check = validate_continuity(tmp)
    tmp.unlink()
    if not check["ok"]:
        return {"ok": False, "problems": check["problems"]}
    effective = [o for o in ops if o["op"] != "NOOP"]
    if not effective:
        return {"ok": True, "staged": None, "message": "no canon changes"}
    slug = coordinate.replace("/", "-")
    merged_rel = f".harness/proposals/ledger-{slug}.json"
    (root / merged_rel).write_text(json.dumps(merged, indent=2) + "\n",
                                   encoding="utf-8")
    staged = proposals.stage(root, {
        "id": f"prop-ledger-{slug}", "kind": "canon_promotion",
        "source_path": merged_rel,
        "target_path": "series/bible/state-ledger.json",
        "rationale": f"Consolidator subagent extracted {len(effective)} "
                     f"operation(s) from {scene_rel}; human approval required.",
        "citations": [scene_rel], "status": "pending"})
    return {"ok": staged["ok"], "staged": staged.get("proposal")}


def _valid_strengths(strengths):
    return isinstance(strengths, list) and all(
        isinstance(item, dict) and all(
            isinstance(item.get(field), str) and item[field].strip()
            for field in ("evidence", "effect"))
        for item in strengths)


def _ingest_critic(root, role, scene_rel, result):
    """Schema-validate critic issues into the editorial tracker."""
    raw = result.get("issues")
    if not isinstance(raw, list):
        return {"ok": False, "problems": ["result has no issues list"]}
    strengths = result.get("strengths", [])
    response = result.get("reader_response", "")
    if not _valid_strengths(strengths) or not isinstance(response, str):
        return {"ok": False, "problems": ["invalid strengths or reader_response"]}
    tracker = root / ".harness/editorial_issues.jsonl"
    existing = 0
    if tracker.exists():
        existing = len([l for l in tracker.read_text(encoding="utf-8")
                        .splitlines() if l.strip()])
    issues, problems = [], []
    for i, item in enumerate(raw):
        if not isinstance(item, dict):
            problems.append("each issue must be an object")
            continue
        issue = {
            "id": f"iss-{role}-{existing + i + 1:03d}",
            "severity": item.get("severity", "note"),
            "category": f"{role}:{item.get('category', 'general')}",
            "location": f"{scene_rel} {item.get('location', '')}".strip(),
            "evidence": item.get("evidence", ""),
            "stet_lock": False, "status": "open",
        }
        for field in ("reader_impact", "revision_goal"):
            if field in item:
                issue[field] = item[field]
        issue["root_cause_id"] = (item.get("root_cause_id") or issue["id"]).lower()
        errs = _schema_problems("editorial-issue", issue)
        if errs:
            problems.append(str(errs))
        else:
            issues.append(issue)
    if problems:
        return {"ok": False, "problems": problems}
    if any(i["severity"] == "blocker" for i in issues):
        issues = [i for i in issues
                  if i["severity"] not in ("minor", "note")]
    tracker.parent.mkdir(parents=True, exist_ok=True)
    with tracker.open("a", encoding="utf-8") as fh:
        for issue in issues:
            fh.write(json.dumps(issue, ensure_ascii=False) + "\n")
    return {"ok": True, "issues": issues, "strengths": strengths,
            "reader_response": response,
            "serious": sum(1 for i in issues
                           if i["severity"] in ("blocker", "major"))}


def _ingest_writer(root, role, scene_rel, coordinate, result):
    """Write writer prose to a draft (Tier 3a) with round backup."""
    if "/drafts/" not in scene_rel:
        return {"ok": False, "problems": [
            "writer ingest writes drafts only (Tier 3a)"]}
    prose = str(result.get("prose", "")).strip()
    if prose.startswith("```"):
        prose = prose.strip("`")
        prose = prose[prose.find("\n") + 1:] if "\n" in prose else prose
        prose = prose.strip()
    if not prose:
        return {"ok": False, "problems": ["result has no prose"]}
    entry = queue_entry(root, coordinate)
    if entry["revision_round"] > MAX_REVISIONS:
        _set_entry(root, coordinate, status="blocked")
        return {"ok": False, "action": "escalate_to_human",
                "message": f"revision_round {entry['revision_round']} exceeds "
                           f"max {MAX_REVISIONS}; Tier 2 HITL interrupt"}
    scene_path = root / scene_rel
    fm = {}
    if scene_path.exists():
        fm, _ = read_markdown(scene_path)
        backup = scene_path.with_name(
            f"{scene_path.stem}-round{entry['revision_round']}.md")
        shutil.copyfile(scene_path, backup)
    front = ""
    if fm:
        front = "---\n" + yaml.safe_dump(fm, sort_keys=False) + "---\n"
    scene_path.parent.mkdir(parents=True, exist_ok=True)
    scene_path.write_text(front + prose + "\n", encoding="utf-8")
    _set_entry(root, coordinate,
               revision_round=entry["revision_round"] + 1,
               status="auditing")
    return {"ok": True, "written": scene_rel,
            "revision_round": entry["revision_round"] + 1,
            "next": "run critics + validate, then HITL promotion"}


def _stylometric_drift(before: str, after: str) -> dict:
    """Compare voice markers before/after; flag large drift."""
    import re as _re
    def stats(text):
        words = text.split()
        sentences = [s for s in _re.split(r"[.!?]+", text) if s.strip()]
        contractions = len(_re.findall(r"\w+'\w+", text))
        first_person = len(_re.findall(r"(?i)\b(I|me|my|mine)\b", text))
        n = max(len(words), 1)
        return {"contraction_rate": contractions / n,
                "first_person_density": first_person / n,
                "avg_sentence_len": n / max(len(sentences), 1)}
    b, a = stats(before), stats(after)
    drift = {k: round(abs(a[k] - b[k]), 4) for k in b}
    drift["flagged"] = (drift["contraction_rate"] > 0.05
                        or drift["first_person_density"] > 0.05
                        or drift["avg_sentence_len"] > 8)
    return drift


def _ingest_line_editor(root, scene_rel, coordinate, result):
    """REV-02: surgical SEARCH/REPLACE variants, never full rewrites."""
    import hashlib as _hashlib
    from .editorial import structure_locked
    book = book_of(scene_rel)
    if isinstance(result, str) or "prose" in (result or {}):
        return {"ok": False, "problems": [
            "full-passage rewrites rejected: emit SEARCH/REPLACE variants"]}
    escalation = result.get("developmental_escalation")
    if escalation:
        path = root / "books" / book / "planning/developmental-escalation.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(
            {"scene": scene_rel, "escalation": escalation}, indent=2) + "\n",
            encoding="utf-8")
        return {"ok": True, "action": "escalate_developmental",
                "written": str(path.relative_to(root))}
    if not structure_locked(root, book):
        return {"ok": False, "problems": [
            "STRUCTURAL_FREEZE not signed off: line editing blocked"]}
    scene_path = root / scene_rel
    signoff = json.loads((root / "books" / book
                          / "planning/structural-signoff.json")
                         .read_text(encoding="utf-8"))
    hashes = signoff.get("scene_hashes", {})
    if scene_rel in hashes and hashes[scene_rel] != _hashlib.sha256(
            scene_path.read_bytes()).hexdigest():
        return {"ok": False, "problems": [
            "scene hash differs from structural signoff; re-freeze first"]}
    _, body = read_markdown(scene_path)
    variants = result.get("variants")
    if not isinstance(variants, list) or not variants:
        return {"ok": False, "problems": ["result has no variants list"]}
    # Active stet spans from tracker + voice profile.
    stet = []
    tracker = root / ".harness/editorial_issues.jsonl"
    if tracker.exists():
        for line in tracker.read_text(encoding="utf-8").splitlines():
            if line.strip():
                issue = json.loads(line)
                if issue.get("stet_lock"):
                    stet.append(issue.get("evidence", ""))
    profile = root / "craft/voice-profile.json"
    if profile.exists():
        stet += json.loads(profile.read_text(encoding="utf-8")) \
            .get("stet_spans", [])
    checked, problems = [], []
    for variant in variants:
        anchor = variant.get("search_anchor", "")
        count = body.count(anchor) if anchor else 0
        if count != 1:
            problems.append(
                f"variant {variant.get('variant_id')}: search_anchor "
                f"matches {count} times (must be unique)")
            continue
        patched = body.replace(anchor, variant.get("replace_block", ""), 1)
        gate = check_line_edit(root, body, patched,
                               stet_spans=[s for s in stet if s], book=book)
        drift = _stylometric_drift(body, patched)
        entry = {**variant, "churn": gate["churn"],
                 "converged": gate["churn"] < 0.03,
                 "stylometric_drift": drift, "gate_ok": gate["ok"]}
        if not gate["ok"]:
            problems += gate["problems"]
        checked.append(entry)
    if problems:
        return {"ok": False, "problems": problems, "variants": checked}
    slug = coordinate.replace("/", "-")
    staged = proposals.stage(root, {
        "id": f"prop-line-{slug}", "kind": "search_replace",
        "source_path": scene_rel, "target_path": scene_rel,
        "rationale": f"{len(checked)} surgical variant(s) for HITL "
                     f"selection; draft untouched until approval.",
        "citations": [scene_rel], "status": "pending",
        "variants": checked})
    return {"ok": staged["ok"], "staged": staged.get("proposal"),
            "variants": checked,
            "converged": all(v["converged"] for v in checked)}
