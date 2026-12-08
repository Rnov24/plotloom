"""Static workspace dashboard (FR-049 web, reduced to a generated
single-file HTML report: no server, no build step, opens anywhere).
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from . import proposals
from .audit import ced_audit, dome_check, telemetry
from .lint import lint_workspace
from .pipeline import status as pipeline_status


def render_dashboard(root: Path) -> Path:
    """Render the static single-file HTML status dashboard."""
    root = Path(root)
    lint = lint_workspace(root)
    ced = ced_audit(root)
    dome = dome_check(root)
    tele = telemetry(root)
    pipe = pipeline_status(root)
    pending = [p for p in proposals.list_proposals(root)
               if p["status"] == "pending"]
    issues_path = root / ".harness/editorial_issues.jsonl"
    issues = [json.loads(l) for l in issues_path.read_text(
        encoding="utf-8").splitlines() if l.strip()] if issues_path.exists() else []

    def rows(items, cols):
        return "".join("<tr>" + "".join(
            f"<td>{html.escape(str(i.get(c, '')))}</td>" for c in cols) + "</tr>"
            for i in items) or '<tr><td colspan="9">none</td></tr>'

    doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Plotloom dashboard</title>
<style>body{{font-family:system-ui,sans-serif;margin:2rem;max-width:60rem}}
table{{border-collapse:collapse;width:100%;margin:.5rem 0 1.5rem}}
td,th{{border:1px solid #ccc;padding:.35rem .5rem;text-align:left;font-size:.9rem}}
.ok{{color:#137333}}.bad{{color:#b3261e}}</style></head><body>
<h1>Plotloom dashboard</h1>
<p>Workspace: {html.escape(str(root))}</p>
<h2>Pipeline</h2>
<p>Stage: <strong>{html.escape(pipe['stage'])}</strong> of
{html.escape(' → '.join(pipe['stages']))}</p>
<h2>Quality gates</h2>
<table><tr><th>Gate</th><th>Result</th></tr>
<tr><td>Lint</td><td class="{'ok' if lint['ok'] else 'bad'}">
{lint['errors']} errors, {lint['warnings']} warnings</td></tr>
<tr><td>CED per 10K words</td><td class="{'ok' if ced['ok'] else 'bad'}">
{ced['ced_per_10k']} (target ≤ {ced['target']})</td></tr>
<tr><td>DOME conflicts</td><td class="{'ok' if dome['ok'] else 'bad'}">
{len(dome['problems'])}</td></tr>
<tr><td>Total words (raw)</td><td>{tele['total_words']}</td></tr>
<tr><td>AI-pattern hits</td><td>{tele['ai_pattern_hits']}</td></tr></table>
<h2>Scenes</h2>
<table><tr><th>Scene</th><th>Words</th><th>Dialogue</th><th>Conflict</th></tr>
{rows(tele['scenes'], ['scene', 'words', 'dialogue_ratio', 'conflict_beat_ratio'])}
</table>
<h2>Pending proposals (human approval)</h2>
<table><tr><th>Id</th><th>Kind</th><th>Target</th><th>Rationale</th></tr>
{rows(pending, ['id', 'kind', 'target_path', 'rationale'])}</table>
<h2>Editorial issues</h2>
<table><tr><th>Id</th><th>Severity</th><th>Category</th><th>Location</th></tr>
{rows(issues, ['id', 'severity', 'category', 'location'])}</table>
</body></html>"""
    out = root / ".harness/dashboard.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    return out
