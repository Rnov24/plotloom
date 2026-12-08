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


