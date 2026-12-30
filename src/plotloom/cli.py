"""plotloom CLI: init, lint, index, search, context, review, mcp."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import proposals
from .context import assemble
from .indexer import build_index, search, staleness
from .lint import lint_workspace
from .mcp_server import serve
from .scaffold import init_workspace
from .installer import install
from .audit import chapter_state, ced_audit, dome_check, pretag, telemetry
from .export import export_all, export_webnovel
from .pipeline import advance as pipeline_advance
from .pipeline import escalate_developmental, pivot_to_architect
from .pipeline import status as pipeline_status
from .retrieval import hybrid_search
from .trust import verify_skills
from .agents import ingest_result, make_packet
from .validators import SKILL_NAME_TO_ID, VALIDATORS


def _print(obj) -> None:
    """Print a result as stable, human-readable JSON."""
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def main(argv=None) -> int:
    """CLI entry point; returns a process exit code."""
    parser = argparse.ArgumentParser(prog="plotloom")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("chapter-state", help="Editor-only accepted chapter and planning review")
    p.add_argument("workspace")
    p.add_argument("coordinate")
    p = sub.add_parser("init"); p.add_argument("workspace")
    p.add_argument("--title", default="Untitled Novel")
    for name in ("lint", "index", "mcp"):
        p = sub.add_parser(name); p.add_argument("workspace")
    p = sub.add_parser("search"); p.add_argument("workspace"); p.add_argument("query")
    p.add_argument("--until"); p.add_argument("--limit", type=int, default=10)
    p.add_argument("--hybrid", action="store_true")
    p = sub.add_parser("context"); p.add_argument("workspace")
    p.add_argument("--pov", required=True); p.add_argument("--at", required=True)
    p.add_argument("--query", default=""); p.add_argument("--max-tokens", type=int, default=32000)
    p.add_argument("--full", action="store_true", help="include context text")
    p = sub.add_parser("staleness"); p.add_argument("workspace"); p.add_argument("entity_id")
    p = sub.add_parser("validate"); p.add_argument("workspace")
    p.add_argument("skill", help="SKL-001..SKL-012 or skill name")
    p.add_argument("path", nargs="?")
    p.add_argument("--spec"); p.add_argument("--before")
    p = sub.add_parser("install"); p.add_argument("workspace")
    p.add_argument("--target", default="all",
                   choices=["claude", "codex", "agents", "all"])
    p.add_argument("--title", default="Untitled Novel")
    for name in ("audit", "dome", "telemetry", "export", "trust"):
        p = sub.add_parser(name); p.add_argument("workspace")
        if name == "trust":
            p.add_argument("--pin", action="store_true")
        if name == "export":
            p.add_argument("--book", default="book-01", help="book directory ID")
            p.add_argument("--format", choices=("reading", "webnovel"),
                           default="reading")
    p = sub.add_parser("pretag"); p.add_argument("workspace"); p.add_argument("scene")
    p = sub.add_parser("pipeline"); p.add_argument("workspace")
    p.add_argument("action", choices=["status", "advance",
        "pivot-to-architect", "escalate-developmental"])
    p = sub.add_parser("packet"); p.add_argument("workspace")
    p.add_argument("role"); p.add_argument("scene")
    p.add_argument("--spec")
    p.add_argument("--problems", type=Path, help="JSON issues array or editorial brief object")
    p = sub.add_parser("ingest"); p.add_argument("workspace")
    p.add_argument("role"); p.add_argument("scene"); p.add_argument("result")
    p = sub.add_parser("review"); p.add_argument("workspace")
    p.add_argument("action", choices=["list", "approve", "reject"])
    p.add_argument("proposal_id", nargs="?")
    p.add_argument("--variant")

    args = parser.parse_args(argv)
    ws = Path(args.workspace)

    if args.cmd == "chapter-state":
        report = chapter_state(ws, args.coordinate)
        _print(report)
        return 0 if report["ok"] else 1
    if args.cmd == "init":
        _print(init_workspace(ws, args.title)); return 0
    if args.cmd == "lint":
        result = lint_workspace(ws); _print(result)
        return 0 if result["ok"] else 1
    if args.cmd == "index":
        _print(build_index(ws)); return 0
    if args.cmd == "search":
        fn = hybrid_search if args.hybrid else search
        _print(fn(ws, args.query, args.until, args.limit)); return 0
    if args.cmd == "context":
        try:
            result = assemble(ws, args.pov, args.at, args.query, args.max_tokens)
        except ValueError as exc:
            _print({"ok": False, "problems": [str(exc)]})
            return 1
        if not args.full:
            result = {k: v for k, v in result.items() if k != "context"}
        _print(result); return 0
    if args.cmd == "staleness":
        _print({"entity": args.entity_id, "dependents": staleness(ws, args.entity_id)})
        return 0
    if args.cmd == "validate":
        skl = SKILL_NAME_TO_ID.get(args.skill, args.skill.upper())
        if skl not in VALIDATORS:
            print(f"unknown skill: {args.skill}", file=sys.stderr); return 2
        def _resolve(value):
            path = Path(value)
            return path if path.is_absolute() or path.exists() else ws / path
        kw = {k: _resolve(v) for k, v in
              (("spec", args.spec), ("before", args.before)) if v}
        target = _resolve(args.path) if args.path else ws
        result = VALIDATORS[skl](ws, target, kw)
        _print(result); return 0 if result["ok"] else 1
    if args.cmd == "install":
        _print(install(ws, args.target, args.title)); return 0
    if args.cmd in ("audit", "dome", "telemetry", "export",
                    "trust", "pretag", "pipeline"):
        if True:
            if args.cmd == "audit":
                result = ced_audit(ws)
            elif args.cmd == "dome":
                result = dome_check(ws)
            elif args.cmd == "telemetry":
                result = telemetry(ws)
            elif args.cmd == "export":
                export = export_webnovel if args.format == "webnovel" else export_all
                result = export(ws, args.book)
            elif args.cmd == "trust":
                result = verify_skills(ws, pin=args.pin)
            elif args.cmd == "pretag":
                result = {"ok": True, **pretag(ws, args.scene)}
            else:
                result = {"status": pipeline_status,
                          "advance": pipeline_advance,
                          "pivot-to-architect": pivot_to_architect,
                          "escalate-developmental":
                              escalate_developmental}[args.action](ws)
        _print(result)
        return 0 if result.get("ok", True) else 1
    if args.cmd == "packet":
        try:
            problems = None
            if args.problems is not None:
                if args.role != "scene-writer":
                    raise ValueError("--problems is only supported for scene-writer")
                problems = json.loads(args.problems.read_text(encoding="utf-8"))
                if not isinstance(problems, (list, dict)):
                    raise ValueError("--problems must contain a JSON array or editorial brief object")
            _print(make_packet(ws, args.role, args.scene, args.spec, problems))
        except (OSError, ValueError) as e:
            print(str(e), file=sys.stderr); return 2
        return 0
    if args.cmd == "ingest":
        raw_text = Path(args.result).read_text(encoding="utf-8")
        result_data = raw_text if args.result.endswith(".md") \
            else json.loads(raw_text)
        result = ingest_result(ws, args.role, args.scene, result_data)
        _print(result); return 0 if result["ok"] else 1
    if args.cmd == "review":
        if args.action == "list":
            _print(proposals.list_proposals(ws)); return 0
        if not args.proposal_id:
            print("proposal_id required", file=sys.stderr); return 2
        result = proposals.decide(ws, args.proposal_id,
                                  args.action == "approve",
                                  variant_id=args.variant)
        _print(result); return 0 if result["ok"] else 1
    if args.cmd == "mcp":
        serve(ws); return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
