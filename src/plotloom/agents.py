"""Agentic-first delegation layer.

Primary runtime model: the host agent (Claude Code, Hermes, Codex,
Muse, agy) is the Chief Author. It does not write every scene or
critique itself; it delegates bounded packets to isolated subagents
(scene writer, three critics, consolidator, editors) and runs the
deterministic gates on whatever they return.

`make_packet` builds a self-contained delegation packet for a role.
`ingest_result` validates a subagent's returned JSON through exactly
the same deterministic gates as the headless API path, then stages
proposals / tracker entries / draft revisions. Subagents never write
canon, never see each other's critiques, and the writer is singular.

The direct-API modules (consolidator/critic/revision/forecast) remain
as a headless fallback for CI or no-agent environments.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import yaml

from . import proposals
from .consolidator import _apply, _validate_ops
from .context import assemble
from .critic import CRITICS, blind
from .editorial import MAX_REVISIONS
from .epistemic import load_ledger
from .frontmatter import read_markdown
from .indexer import coordinate_of
from .revision import _set_entry, queue_entry
from .validators import _schema_problems, validate_continuity

ROLES = {
    "scene-writer": {
        "skills": ["scene-writing", "dialogue-subtext", "emotional-storytelling"],
        "description": "Drafts or revises one scene in a single unified pass "
                       "from a bounded POV context pack. Single writer only.",
        "tools": ["Read", "Write"],
        "output": {"prose": "<full scene prose in Markdown>"},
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
        "output": {"prose": "<full revised scene prose>"},
    },
}

FORBIDDEN = ["series/locked/**", "craft/**", "books/*/raw/**",
             "series/bible/** (canon changes go through proposals)"]


def render_agent_md(role: str) -> str:
    spec = ROLES[role]
    return f"""---
name: {role}
description: {spec['description']}
tools: {', '.join(spec['tools'])}
model: inherit
---

You are the Plotloom {role} subagent. You receive one bounded packet
from the Chief Author and return only the JSON output contract in it.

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
                spec_rel: str | None = None, problems: list | None = None) -> dict:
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
    if role == "scene-writer":
        spec = {}
        pov = "char-protagonist"
        if spec_rel:
            spec = yaml.safe_load((root / spec_rel).read_text(encoding="utf-8")) or {}
            pov = spec.get("pov_character_id", pov)
            packet["scene_spec"] = spec
        ctx = assemble(root, pov, coordinate,
                       query=spec.get("goal", ""))
        packet["context_pack"] = ctx["context"]
        packet["context_meta"] = {k: ctx[k] for k in
                                  ("prefix_sha256", "estimated_tokens",
                                   "belief_facts")}
        if problems:
            packet["problems_to_fix"] = problems
        if scene_path.exists():
            _, body = read_markdown(scene_path)
            packet["current_draft"] = body
    elif role in ("plot-critic", "continuity-auditor", "voice-critic"):
        _, body = read_markdown(scene_path)
        critic_key = {"plot-critic": "plot",
                      "continuity-auditor": "continuity",
                      "voice-critic": "voice"}[role]
        packet["mandate"] = CRITICS[critic_key]
        packet["scene_text_blinded"] = blind(body)
        if role == "continuity-auditor":
            ledger = load_ledger(root)
            packet["known_facts"] = [
                {"fact_id": f["fact_id"], "statement": f["statement"]}
                for f in ledger.get("facts", [])]
    elif role == "consolidator":
        _, body = read_markdown(scene_path)
        packet["scene_text"] = body
        packet["existing_ledger"] = load_ledger(root)
        packet["citation_rule"] = (
            f"Every operation's source_chunk_id must start with {scene_rel}")
    elif role in ("developmental-editor", "line-editor"):
        _, body = read_markdown(scene_path)
        packet["scene_text"] = body
        if role == "line-editor":
            from .editorial import structure_locked
            packet["structure_locked"] = structure_locked(root)
    return packet


def ingest_result(root: Path, role: str, scene_rel: str, result: dict) -> dict:
    """Validate + stage a subagent result through the deterministic gates."""
    root = Path(root)
    coordinate = "/".join(coordinate_of(scene_rel).split("/")[:2])
    if role == "consolidator":
        return _ingest_consolidator(root, scene_rel, coordinate, result)
    if role in ("plot-critic", "continuity-auditor", "voice-critic"):
        return _ingest_critic(root, role, scene_rel, result)
    if role in ("scene-writer", "line-editor"):
        return _ingest_writer(root, role, scene_rel, coordinate, result)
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


def _ingest_critic(root, role, scene_rel, result):
    raw = result.get("issues")
    if not isinstance(raw, list):
        return {"ok": False, "problems": ["result has no issues list"]}
    tracker = root / ".harness/editorial_issues.jsonl"
    existing = 0
    if tracker.exists():
        existing = len([l for l in tracker.read_text(encoding="utf-8")
                        .splitlines() if l.strip()])
    issues, problems = [], []
    for i, item in enumerate(raw):
        issue = {
            "id": f"iss-{role}-{existing + i + 1:03d}",
            "severity": item.get("severity", "note"),
            "category": f"{role}:{item.get('category', 'general')}",
            "location": f"{scene_rel} {item.get('location', '')}".strip(),
            "evidence": item.get("evidence", ""),
            "stet_lock": False, "status": "open",
        }
        issue["root_cause_id"] = issue["id"]
        errs = _schema_problems("editorial-issue", issue)
        if errs:
            problems.append(str(errs))
        else:
            issues.append(issue)
    if problems:
        return {"ok": False, "problems": problems}
    tracker.parent.mkdir(parents=True, exist_ok=True)
    with tracker.open("a", encoding="utf-8") as fh:
        for issue in issues:
            fh.write(json.dumps(issue, ensure_ascii=False) + "\n")
    return {"ok": True, "issues": issues,
            "serious": sum(1 for i in issues
                           if i["severity"] in ("blocker", "major"))}


def _ingest_writer(root, role, scene_rel, coordinate, result):
    if "/drafts/" not in scene_rel:
        return {"ok": False, "problems": [
            "writer ingest writes drafts only (Tier 3a)"]}
    if role == "line-editor":
        from .editorial import structure_locked
        if not structure_locked(root):
            return {"ok": False, "problems": [
                "STRUCTURAL_FREEZE not signed off: line editing blocked"]}
    prose = str(result.get("prose", "")).strip()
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
        backup = scene_path.with_suffix(
            f".round{entry['revision_round']}.md")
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
