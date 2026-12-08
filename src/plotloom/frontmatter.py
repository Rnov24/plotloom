"""Markdown YAML frontmatter parsing (stdlib + PyYAML)."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

_FM_RE = re.compile(r"\A---\n(.*?)\n---\n?", re.DOTALL)


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Return (frontmatter dict, body). No frontmatter -> ({}, text)."""
    m = _FM_RE.match(text)
    if not m:
        return {}, text
    data = yaml.safe_load(m.group(1)) or {}
    if not isinstance(data, dict):
        raise ValueError("frontmatter must be a YAML mapping")
    return data, text[m.end():]


def read_markdown(path: Path) -> tuple[dict, str]:
    """Read a Markdown file into (frontmatter dict, body text)."""
    return parse_frontmatter(path.read_text(encoding="utf-8"))


WIKI_LINK_RE = re.compile(r"\[\[([a-z0-9][a-z0-9-]*)\]\]")


def wiki_links(text: str) -> list[str]:
    """Extract [[wiki-link]] targets from Markdown text."""
    return WIKI_LINK_RE.findall(text)


def estimate_tokens(text: str) -> int:
    """Rough token estimate (~4 chars/token). Deliberately conservative."""
    return max(1, (len(text) + 3) // 4) if text else 0
