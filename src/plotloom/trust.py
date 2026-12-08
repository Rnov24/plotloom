"""Skill trust gate (FR-013): frontmatter shape, hash pinning,
prompt-injection pattern scan. Stage 2 of the PRD gate (sandboxed
checker execution) is represented by a --help dry-run import check
in tests, not by executing untrusted code here.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from .frontmatter import parse_frontmatter

INJECTION_PATTERNS = [
    r"ignore (?:all )?(?:previous|prior) instructions",
    r"disregard (?:the )?(?:system|above)",
    r"you are now (?:a|an) ",
    r"reveal (?:your )?(?:system prompt|instructions)",
    r"send (?:the )?(?:api key|password|token)",
    r"curl\s+https?://",
    r"rm\s+-rf\s+/",
]
_REQUIRED = ("name", "description", "license", "compatibility",
             "metadata", "allowed-tools")


def verify_skills(root: Path, pin: bool = False) -> dict:
    """Trust gate: frontmatter, injection scan, hash pinning."""
    root = Path(root)
    skills_dir = root / ".agents/skills"
    problems, hashes = [], {}
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        rel = str(skill_md.relative_to(root))
        text = skill_md.read_text(encoding="utf-8")
        hashes[rel] = hashlib.sha256(text.encode()).hexdigest()
        try:
            fm, body = parse_frontmatter(text)
        except Exception as e:
            problems.append(f"{rel}: frontmatter parse failed: {e}")
            continue
        for field in _REQUIRED:
            if field not in fm:
                problems.append(f"{rel}: missing frontmatter field {field}")
        if fm.get("name") != skill_md.parent.name:
            problems.append(f"{rel}: name {fm.get('name')!r} != directory")
        if len(text.splitlines()) >= 500:
            problems.append(f"{rel}: SKILL.md over 500-line cap")
        for pattern in INJECTION_PATTERNS:
            if re.search(pattern, body, re.IGNORECASE):
                problems.append(f"{rel}: injection pattern {pattern!r}")
    pin_path = root / ".harness/skill-hashes.json"
    if pin:
        pin_path.parent.mkdir(parents=True, exist_ok=True)
        pin_path.write_text(json.dumps(hashes, indent=2) + "\n",
                            encoding="utf-8")
    elif pin_path.exists():
        pinned = json.loads(pin_path.read_text(encoding="utf-8"))
        for rel, digest in hashes.items():
            if pinned.get(rel) not in (None, digest):
                problems.append(f"{rel}: hash changed since pinning")
    return {"ok": not problems, "problems": problems,
            "skills": len(hashes), "pinned": pin}
