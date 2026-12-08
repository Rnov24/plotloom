"""Metadata-blinded isolated critics (ENG-402, FR-042/043).

Three critics (plot, continuity, voice) run in separate calls with
frontmatter and author/date metadata stripped, never debating each
other. Output is typed EditorialIssue JSON, schema-validated and
deduplicated before it touches the tracker. Critics cannot edit
prose: the scene hash is verified unchanged (zero-diff, SKL-010).
Scores are diagnostic; no bestseller probability is ever emitted.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from .frontmatter import read_markdown
from .llm import LLMClient
from .validators import _schema_problems

CRITICS = {
    "plot": "You are a plot/arc critic. Check causality, scene goal, "
            "conflict, outcome, and whether the scene changes anything.",
    "continuity": "You are a continuity critic. Check contradictions with "
                  "the supplied facts, timeline, and character knowledge. "
                  "A character lying or being wrong is not a contradiction.",
    "voice": "You are a voice/line critic. Check dialogue subtext, rhythm, "
             "cliche, and exposition. Do not rewrite; only report.",
}

SYSTEM_SUFFIX = """
Return ONLY JSON: {"issues": [{"severity": "blocker|major|minor|note",
"category": "<short>", "location": "<paragraph or quote>",
"evidence": "<verbatim quote or precise observation>"}]}
Report only problems you can evidence from the text. An empty list is
a valid answer. Never output scores or probabilities."""


def blind(body: str) -> str:
    """Strip metadata that biases critics (provenance/recency, R16)."""
    body = re.sub(r"(?im)^(author|date|verified|generated|model):.*$", "", body)
    body = re.sub(r"(?i)\b(round\d+|draft\s*\d+|v\d+)\b", "", body)
    body = re.sub(r"books/book-\d+/\S+", "", body)
    body = re.sub(r"20\d\d-\d\d-\d\d", "", body)
    return body.strip()


def critique_scene(root: Path, scene_rel: str, facts_context: str = "",
                   client: LLMClient | None = None,
                   critics: tuple = ("plot", "continuity", "voice")) -> dict:
    """Run isolated blinded critics; zero-diff on the scene."""
    root = Path(root)
    client = client or LLMClient()
    scene_path = root / scene_rel
    before_hash = hashlib.sha256(scene_path.read_bytes()).hexdigest()
    _, body = read_markdown(scene_path)
    text = blind(body)
    issues, problems = [], []
    for name in critics:
        user = f"Scene:\n{text}"
        if name == "continuity" and facts_context:
            user += f"\n\nKnown facts:\n{facts_context}"
        out = client.chat_json("critic", CRITICS[name] + SYSTEM_SUFFIX, user)
        raw = out.get("issues")
        if not isinstance(raw, list):
            problems.append(f"{name} critic returned no issues list")
            continue
        for item in raw:
            issue = {
                "id": f"iss-{name}-{len(issues) + 1:03d}",
                "severity": item.get("severity", "note"),
                "category": f"{name}:{item.get('category', 'general')}",
                "location": f"{scene_rel} {item.get('location', '')}".strip(),
                "evidence": item.get("evidence", ""),
                "stet_lock": False, "status": "open",
            }
            issue["root_cause_id"] = (item.get("root_cause_id") or issue["id"]).lower()
            errs = _schema_problems("editorial-issue", issue)
            if errs:
                problems.append(f"{name} critic issue invalid: {errs}")
            else:
                issues.append(issue)
    # Cluster shared category+location causes under one RC id (REV-07).
    clusters = {}
    for issue in issues:
        key = (issue["category"].split(":")[-1],
               issue["location"].split(" ")[0])
        if issue["root_cause_id"] == issue["id"]:
            if key in clusters:
                issue["root_cause_id"] = clusters[key]
            else:
                clusters[key] = f"rc-{len(clusters) + 1:03d}"
                issue["root_cause_id"] = clusters[key]
    if any(i["severity"] == "blocker" for i in issues):
        issues = [i for i in issues
                  if i["severity"] not in ("minor", "note")]
    # Dedupe identical category+evidence across critics.
    seen, deduped = set(), []
    for issue in issues:
        key = (issue["category"].split(":")[-1], issue["evidence"][:80])
        if key not in seen:
            seen.add(key)
            deduped.append(issue)
    if hashlib.sha256(scene_path.read_bytes()).hexdigest() != before_hash:
        return {"ok": False, "problems": ["critic mutated the scene (zero-diff violated)"]}
    if problems:
        return {"ok": False, "problems": problems, "issues": deduped}
    tracker = root / ".harness/editorial_issues.jsonl"
    tracker.parent.mkdir(parents=True, exist_ok=True)
    with tracker.open("a", encoding="utf-8") as fh:
        for issue in deduped:
            fh.write(json.dumps(issue, ensure_ascii=False) + "\n")
    return {"ok": True, "issues": deduped,
            "blockers": sum(1 for i in deduped if i["severity"] == "blocker"),
            "majors": sum(1 for i in deduped if i["severity"] == "major")}
