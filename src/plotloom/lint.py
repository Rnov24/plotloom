"""Layer 1 deterministic immune system (ENG-102, FR-041/044).

Zero-LLM checks: naming, frontmatter schema, JSON artifact schema,
wiki-link integrity, tier citation rules, world-invariant budget,
P90-style AI-pattern ceiling (advisory list, dialogue exempt).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator

from .frontmatter import estimate_tokens, read_markdown, wiki_links
from .schemas import SCHEMAS

KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*\.(md|json|yaml)$")
ENTRYPOINTS = {"AGENTS.md", "CLAUDE.md", "SKILL.md", "README.md"}
SKIP_DIRS = {".index", ".locks", ".worktrees", ".git", "__pycache__"}

# Deterministic AI-pattern markers. PRD calibrates these against a P90
# masterwork ceiling; until that corpus exists they are advisory
# warnings, never hard quality gates (see IMPLEMENTATION_STATUS.md).
AI_PATTERNS = [
    r"\bdelve\b", r"\btapestry\b", r"\btestament to\b", r"\bin the realm of\b",
    r"\bnavigat\w+ the complexities\b", r"\ba sense of\b.{0,30}\bwashed over\b",
    r"\bheart (?:pounded|raced) in (?:his|her|their) chest\b",
    r"\bbreath (?:he|she|they) didn'?t know\b",
    r"\beyes (?:widened|narrowed)\b", r"\bshiver (?:ran|down)\b",
]
_AI_RE = [re.compile(p, re.IGNORECASE) for p in AI_PATTERNS]


def _iter_files(root: Path):
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            yield path


def _schema_for(root: Path, name: str) -> dict:
    local = root / ".schemas" / f"{name}.schema.json"
    if local.exists():
        return json.loads(local.read_text(encoding="utf-8"))
    return SCHEMAS[name]


def _validate(root: Path, schema_name: str, data, where: str, issues: list):
    validator = Draft202012Validator(_schema_for(root, schema_name))
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in err.path) or "(root)"
        issues.append({"severity": "error", "file": where,
                       "message": f"schema {schema_name} at {loc}: {err.message}"})


# JSON artifact filename -> schema name
JSON_SCHEMAS = {
    "premise-contract.json": "premise-contract",
    "world-invariants.json": "world-invariants",
    "plot-graph.json": "plot-graph",
    "obligations.json": "obligations",
    "state-ledger.json": "state-ledger",
    "positioning-brief.json": "positioning-brief",
    "scene_queue.json": "scene-queue",
}


def ai_pattern_hits(text: str) -> list[dict]:
    """Pattern hits outside quoted dialogue (dialogue is exempt, R15)."""
    narration = re.sub(r'"[^"]*"|“[^”]*”', " ", text)
    hits = []
    for rx in _AI_RE:
        for m in rx.finditer(narration):
            hits.append({"pattern": rx.pattern, "match": m.group(0)})
    return hits


def lint_workspace(root: Path) -> dict:
    """Deterministic workspace lint; returns ok/errors/warnings."""
    root = Path(root)
    issues: list[dict] = []
    known_ids: dict[str, str] = {}
    docs: list[tuple[Path, dict, str]] = []

    for path in _iter_files(root):
        rel = str(path.relative_to(root))
        # Kebab-case governs content artifacts; harness internals
        # (.harness/scene_queue.json, .schemas/*.schema.json, adapters)
        # keep the names the PRD tree itself prescribes.
        internal = rel.split("/")[0] in (".harness", ".schemas", ".agents",
                                          ".claude", ".hermes", "agents")
        if not internal and path.name not in ENTRYPOINTS \
                and path.suffix in (".md", ".json", ".yaml"):
            if not KEBAB_RE.match(path.name) and not path.name.startswith("."):
                issues.append({"severity": "error", "file": rel,
                               "message": "filename must be lowercase kebab-case"})
        if path.suffix == ".md" and ".agents/skills/" not in rel \
                and not rel.startswith((".claude/", ".hermes/", "agents/")):
            try:
                fm, body = read_markdown(path)
            except Exception as e:  # yaml error etc.
                issues.append({"severity": "error", "file": rel,
                               "message": f"frontmatter parse failed: {e}"})
                continue
            docs.append((path, fm, body))
            if fm:
                _validate(root, "base-frontmatter", fm, rel, issues)
                if fm.get("type") == "character":
                    _validate(root, "character", fm, rel, issues)
                if "id" in fm and fm.get("type") not in ("scene", "chapter"):
                    # Scene/chapter ids (sc-01, ch-01) repeat per scope by
                    # design; entity ids must be globally unique.
                    if fm["id"] in known_ids:
                        issues.append({"severity": "error", "file": rel,
                                       "message": f"duplicate id {fm['id']} "
                                                  f"(also in {known_ids[fm['id']]})"})
                    known_ids[fm["id"]] = rel
                    stem = path.stem
                    if stem != fm["id"] and not stem.startswith(("ch-", "sc-")):
                        issues.append({"severity": "warning", "file": rel,
                                       "message": f"filename stem {stem} != id {fm['id']}"})
        if path.name in JSON_SCHEMAS:
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as e:
                issues.append({"severity": "error", "file": rel,
                               "message": f"invalid JSON: {e}"})
                continue
            _validate(root, JSON_SCHEMAS[path.name], data, rel, issues)
            if path.name == "world-invariants.json":
                tokens = estimate_tokens(path.read_text(encoding="utf-8"))
                if tokens > 1500:
                    issues.append({"severity": "error", "file": rel,
                                   "message": f"world invariants ~{tokens} tokens "
                                              f"exceeds 1,500-token budget"})
            if path.name == "plot-graph.json":
                issues += _plot_dag_issues(data, rel)
            if path.name == "obligations.json":
                active = [o for o in data.get("obligations", [])
                          if o.get("status") in ("accepted", "bound")]
                if len(active) > 4:
                    issues.append({"severity": "warning", "file": rel,
                                   "message": f"{len(active)} active obligations; "
                                              f"cap is 4 active subplots per arc"})

    for path, fm, body in docs:
        rel = str(path.relative_to(root))
        for link in wiki_links(body):
            if link not in known_ids:
                issues.append({"severity": "error", "file": rel,
                               "message": f"broken wiki-link [[{link}]]"})
        # Tier rules: Tier 1 canon must cite raw/ or locked/, never planning/.
        if rel.startswith("series/bible/") and fm.get("status") == "canon":
            sources = fm.get("sources") or []
            if not sources:
                issues.append({"severity": "error", "file": rel,
                               "message": "canon artifact has no sources citation"})
            for src in sources:
                ref = src.get("ref", "")
                if "/planning/" in ref or ref.startswith("books/") and "/raw/" not in ref:
                    issues.append({"severity": "error", "file": rel,
                                   "message": f"canon cites non-raw source: {ref}"})
        if "/drafts/" in rel or "/raw/" in rel:
            for hit in ai_pattern_hits(body):
                issues.append({"severity": "warning", "file": rel,
                               "message": f"AI-pattern marker: {hit['match']!r}"})

    errors = [i for i in issues if i["severity"] == "error"]
    return {"workspace": str(root), "ok": not errors,
            "errors": len(errors), "warnings": len(issues) - len(errors),
            "issues": issues}


def _plot_dag_issues(data: dict, rel: str) -> list[dict]:
    issues, nodes = [], {n["id"]: n for n in data.get("nodes", []) if "id" in n}
    for node in nodes.values():
        for parent in node.get("causal_parents", []):
            if parent not in nodes:
                issues.append({"severity": "error", "file": rel,
                               "message": f"node {node['id']} has unknown causal parent {parent}"})
    # Cycle detection (iterative DFS)
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {k: WHITE for k in nodes}
    for start in nodes:
        if color[start] != WHITE:
            continue
        stack = [(start, iter(nodes[start].get("causal_parents", [])))]
        color[start] = GRAY
        while stack:
            node_id, it = stack[-1]
            advanced = False
            for parent in it:
                if parent not in nodes:
                    continue
                if color[parent] == GRAY:
                    issues.append({"severity": "error", "file": rel,
                                   "message": f"causal cycle through {parent}"})
                elif color[parent] == WHITE:
                    color[parent] = GRAY
                    stack.append((parent, iter(nodes[parent].get("causal_parents", []))))
                    advanced = True
                    break
            if not advanced:
                color[node_id] = BLACK
                stack.pop()
    return issues
