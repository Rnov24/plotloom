"""Workspace scaffolding (ENG-101/103): idempotent `init`.

Writes the canonical novel-workspace/ tree from PRD DATA-003 §1.
Existing files are never overwritten; init reports created vs kept.
"""
from __future__ import annotations

import json
from pathlib import Path

from .schemas import SCHEMAS
from .agents import ROLES, render_agent_md
from .skills import REFERENCES, SKILLS, render_checker, render_skill

AGENTS_MD = """# Plotloom workspace

Artifact-based novel production. Canon lives in Git-tracked
Markdown/YAML/JSON; the SQLite index in .index/ is disposable.

## Authority tiers (never violate)
- Tier 0 read-only: AGENTS.md, craft/, series/locked/
- Tier 1 canon: series/bible/ — change only via .harness/proposals/
  with human approval. Every canon assertion cites books/*/raw/
  or a locked axiom. Never cite planning/.
- Tier 2 plans: books/*/planning/ — agent read-write, schema-valid.
- Tier 3a drafts: books/*/drafts/ — single-writer.
- Tier 3b accepted prose: books/*/raw/ — read-only once promoted.

## Working rules
- At most 3 active skills per turn (.agents/skills/, SKL-001..012).
- Drafting context is bounded (<=32K-64K tokens) and POV-filtered:
  Belief[POV] only, never raw Canon_True, never future chapters.
- max_revisions = 2, then escalate to the human. Do not loop.
- Line editing is blocked until planning/structural-signoff.json
  has structure_locked: true. Respect stet locks; churn <= 0.15.
- Scores are diagnostic. Never claim a bestseller probability.

## Orchestration (agentic-first)
You are the Chief Author. Delegate, do not do everything yourself:
- Scene drafting/revision: one scene-writer subagent per scene,
  packet from `plotloom packet . scene-writer <draft> --spec <spec>`.
- Critique: plot-critic, continuity-auditor, voice-critic in
  parallel, isolated, metadata-blinded. They never see each other.
- After a scene: consolidator subagent proposes fact operations.
- Subagent definitions live in .claude/agents/ (Hermes: .hermes/).
- Every subagent result returns through `plotloom ingest`, which
  runs the deterministic gates. Canon promotion stays human-gated.
- Skills never call a model API. The host agent is the model.
  See .harness/DELEGATION.md.

## Commands
- plotloom lint <workspace>
- plotloom index <workspace>
- plotloom search <workspace> "<query>" --until book-01/ch-05
- plotloom context <workspace> --pov char-x --at book-01/ch-01
- plotloom review <workspace> list|approve|reject
"""

INIT_SH = """#!/bin/sh
# 5-step idempotent startup: verify, lint, rebuild index, show queue.
set -eu
WS="${1:-.}"
echo "1/5 workspace: $WS"
test -f "$WS/AGENTS.md" || { echo "not a novel-workspace (no AGENTS.md)"; exit 1; }
echo "2/5 lint"
plotloom lint "$WS" || true
echo "3/5 index"
plotloom index "$WS"
echo "4/5 scene queue"
cat "$WS/.harness/scene_queue.json"
echo "5/5 recent progress"
tail -n 30 "$WS/.harness/progress.txt" 2>/dev/null || true
"""


DELEGATION_MD = """# Delegation protocol (agentic-first)

The host agent is the Chief Author. Subagents are isolated workers
with bounded packets; deterministic CLI gates judge their output;
the human promotes canon and accepted prose.

Per scene:
1. plotloom packet . scene-writer books/book-01/drafts/ch-01/sc-01-x.md \
     --spec books/book-01/planning/ch-01/sc-01-x.yaml
   Delegate the packet to ONE scene-writer subagent.
2. Save its JSON result, then:
   plotloom ingest . scene-writer <draft> result.json
   (writes the draft, backs up the prior round, increments the
   revision counter; round > 2 escalates to the human)
3. Delegate plot-critic, continuity-auditor, voice-critic packets
   in parallel. Ingest each result separately.
4. Fix blocker/major issues via a new scene-writer packet carrying
   problems_to_fix, or escalate at max_revisions = 2.
5. Delegate consolidator; ingest stages a canon proposal.
6. Human reviews: plotloom review . list / approve / reject.

Rules: at most 3 skills per subagent turn; critics never see each
other or author/date metadata; the writer never sees raw canon or
withheld facts (the packet context pack is POV-filtered); nobody
writes series/locked/, craft/, books/*/raw/, or series/bible/
directly. There is no direct-API path; the host agent is the model
call an OpenAI-compatible API directly when no host agent exists.
"""


def _json(obj) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def template_files(title: str = "Untitled Novel") -> dict[str, str]:
    """Every file a fresh workspace starts with, as path->text."""
    files: dict[str, str] = {
        "AGENTS.md": AGENTS_MD,
        "CLAUDE.md": "@AGENTS.md\n",
        ".gitattributes": "*.md diff=prose\n*.json diff=prose\n",
        ".gitignore": ".index/\n.locks/\n.worktrees/\n__pycache__/\n",
        ".claude/settings.json": _json({
            "permissions": {"deny": [
                "Write(series/locked/**)", "Edit(series/locked/**)",
                "Write(books/*/raw/**)", "Edit(books/*/raw/**)",
                "Write(craft/**)", "Edit(craft/**)",
                "Write(series/bible/**)", "Edit(series/bible/**)",
            ]}}),
        ".hermes/skill-bundles/literary-pipeline.yaml": (
            "name: literary-pipeline\nmax_active_skills: 3\nskills:\n"
            + "".join(f"  - {s[1]}\n" for s in SKILLS)
            + "write_approval: true\n"),
        "agents/openai.yaml": (
            "name: plotloom\nallow_implicit_invocation: false\n"
            "skills_dir: .agents/skills\nmcp:\n  command: plotloom\n"
            "  args: [mcp, .]\n"),
        ".harness/init.sh": INIT_SH,
        ".harness/hooks/pre-commit": (
            "#!/bin/sh\n# Tier 0/3b write protection (ENG-103).\n"
            "blocked=$(git diff --cached --name-only | grep -E "
            "'^(series/locked/|series/bible/|craft/|books/[^/]+/raw/)' || true)\n"
            "if [ -n \"$blocked\" ] && [ -z \"$PLOTLOOM_HUMAN\" ] && "
            "[ -z \"$PLOTLOOM_APPROVED_PROMOTION\" ]; then\n"
            "  echo \"Tier 0/1/3b paths are read-only to agents: $blocked\" >&2\n"
            "  echo \"Approved promotion: PLOTLOOM_APPROVED_PROMOTION=1 git commit ...\" >&2\n"
            "  exit 1\nfi\n"),
        ".hermes/approval.yaml": (
            "write_approval: true\nprotected_paths:\n"
            "  - series/locked/**\n  - series/bible/**\n  - craft/**\n  - books/*/raw/**\n"
            "canon_promotion: human_only\n"),
        ".harness/scene_queue.json": _json({"id": "queue-main", "queue": []}),
        ".harness/progress.txt": "",
        ".harness/decision_log.jsonl": "",
        ".harness/editorial_issues.jsonl": "",
        ".harness/cuts_archive.md": "# Cuts archive\n\nTrimmed prose is parked here, never deleted.\n",
        ".harness/proposals/.gitkeep": "",
        "craft/voice-profile.json": _json({"id": "voice-author", "anchors": [],
                                           "notes": "Verbatim style anchors; never compress."}),
        "craft/style-sheet.md": (
            "# Style sheet\n\n"
            "<!-- Author preferences shared with the writer.\n"
            "Record concrete choices for narrative distance, cadence, imagery,\n"
            "humor, emotional directness, and what to leave implicit. Include\n"
            "dialect exceptions and techniques worth preserving. Put short,\n"
            "approved samples in voice-profile.json. Keep spoilers in planning.\n"
            "-->\n"),
        "craft/constraints.yaml": "preclude: []\npromote: []\n",
        "craft/positioning-brief.json": _json({"id": "positioning-main",
                                               "persona_cluster": "commercial"}),
        "series/index.md": f"# {title} — series index\n\nCanon catalog. See bible/index.md.\n",
        "series/locked/world-invariants.json": _json({
            "id": "world-invariants",
            "invariants": [{"id": "rule-example", "rule": "Replace with a real invariant.",
                            "cost": "What using it costs.", "failure_mode": "How it fails."}]}),
        "series/bible/index.md": "# Bible index\n\nCharacters, places, timeline, rules, objects, threads.\n",
        "series/bible/state-ledger.json": _json({
            "id": "state-ledger-main", "facts": [], "beliefs": [],
            "reveals": [], "item_states": []}),
        "series/bible/threads/obligations.json": _json({"id": "obligations-main",
                                                        "obligations": []}),
        "books/book-01/index.md": f"# {title} — book 01\n",
        "books/book-01/planning/premise-contract.json": _json({
            "id": "premise-main", "logline": "Replace me.", "genre": "fantasy",
            "protagonist_id": "char-protagonist",
            "central_conflict": "Replace me.", "target_words": 80000,
            "pov": "third-limited", "tense": "past"}),
        "books/book-01/planning/plot-graph.json": _json({"id": "plot-main", "nodes": []}),
        "books/book-01/planning/beat-sheet.json": _json({"id": "beat-main", "beats": []}),
        "books/book-01/outputs/.gitkeep": "",
        "books/book-01/drafts/.gitkeep": "",
        "books/book-01/raw/.gitkeep": "",
    }
    for role in ROLES:
        files[f".claude/agents/{role}.md"] = render_agent_md(role)
    files[".hermes/agents.yaml"] = (
        "chief_author: host-agent\nsubagents:\n" + "".join(
            f"  - name: {role}\n    skills: [{', '.join(s['skills'])}]\n"
            f"    tools: [{', '.join(s['tools'])}]\n"
            for role, s in ROLES.items())
        + "canon_promotion: human_only\nmax_active_skills: 3\n")
    files[".harness/DELEGATION.md"] = DELEGATION_MD
    for sub in ("characters", "places", "timeline", "rules", "objects", "threads"):
        files[f"series/bible/{sub}/.gitkeep"] = ""
    for name, schema in SCHEMAS.items():
        files[f".schemas/{name}.schema.json"] = _json(schema)
    for skill in SKILLS:
        files[f".agents/skills/{skill[1]}/SKILL.md"] = render_skill(skill)
        files[f".agents/skills/{skill[1]}/scripts/{skill[8]}"] = render_checker(skill)
        refs = REFERENCES.get(skill[1], {})
        if refs:
            for ref_name, ref_text in refs.items():
                files[f".agents/skills/{skill[1]}/references/{ref_name}"] = ref_text
        else:
            files[f".agents/skills/{skill[1]}/references/.gitkeep"] = ""
    return files


def init_workspace(root: Path, title: str = "Untitled Novel") -> dict:
    """Create missing files only. Returns {created: [...], kept: [...]}."""
    root = Path(root)
    created, kept = [], []
    for rel, content in sorted(template_files(title).items()):
        path = root / rel
        if path.exists():
            kept.append(rel)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        if rel.endswith(".sh") or "/scripts/" in rel:
            path.chmod(0o755)
        created.append(rel)
    (root / ".index").mkdir(exist_ok=True)
    return {"workspace": str(root), "created": created, "kept": kept}
