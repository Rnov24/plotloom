"""novel-harness CLI: init, lint, index, search, context, review, mcp."""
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
from .consolidator import consolidate_scene
from .critic import critique_scene
from .llm import LLMClient, LLMError, LLMNotConfigured
from .revision import revise_scene
from .validators import SKILL_NAME_TO_ID, VALIDATORS


def _print(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="novel-harness")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init"); p.add_argument("workspace")
    p.add_argument("--title", default="Untitled Novel")
    for name in ("lint", "index", "mcp"):
        p = sub.add_parser(name); p.add_argument("workspace")
    p = sub.add_parser("search"); p.add_argument("workspace"); p.add_argument("query")
    p.add_argument("--until"); p.add_argument("--limit", type=int, default=10)
    p = sub.add_parser("context"); p.add_argument("workspace")
    p.add_argument("--pov", required=True); p.add_argument("--at", required=True)
    p.add_argument("--query", default=""); p.add_argument("--max-tokens", type=int, default=32000)
    p.add_argument("--full", action="store_true", help="include context text")
    p = sub.add_parser("staleness"); p.add_argument("workspace"); p.add_argument("entity_id")
    p = sub.add_parser("validate"); p.add_argument("workspace")
    p.add_argument("skill", help="SKL-001..SKL-012 or skill name")
    p.add_argument("path", nargs="?")
    p.add_argument("--spec"); p.add_argument("--before")
    for name in ("consolidate", "critique", "revise"):
        p = sub.add_parser(name); p.add_argument("workspace")
        p.add_argument("scene", help="workspace-relative scene path")
        if name == "revise":
            p.add_argument("--spec")
    p = sub.add_parser("review"); p.add_argument("workspace")
    p.add_argument("action", choices=["list", "approve", "reject"])
    p.add_argument("proposal_id", nargs="?")

    args = parser.parse_args(argv)
    ws = Path(args.workspace)

    if args.cmd == "init":
        _print(init_workspace(ws, args.title)); return 0
    if args.cmd == "lint":
        result = lint_workspace(ws); _print(result)
        return 0 if result["ok"] else 1
    if args.cmd == "index":
        _print(build_index(ws)); return 0
    if args.cmd == "search":
        _print(search(ws, args.query, args.until, args.limit)); return 0
    if args.cmd == "context":
        result = assemble(ws, args.pov, args.at, args.query, args.max_tokens)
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
        kw = {k: v for k, v in (("spec", args.spec), ("before", args.before)) if v}
        result = VALIDATORS[skl](ws, Path(args.path) if args.path else ws, kw)
        _print(result); return 0 if result["ok"] else 1
    if args.cmd in ("consolidate", "critique", "revise"):
        try:
            if args.cmd == "consolidate":
                result = consolidate_scene(ws, args.scene)
            elif args.cmd == "critique":
                result = critique_scene(ws, args.scene)
            else:
                result = revise_scene(ws, args.scene, args.spec)
        except (LLMNotConfigured, LLMError) as e:
            print(str(e), file=sys.stderr); return 2
        _print(result); return 0 if result["ok"] else 1
    if args.cmd == "review":
        if args.action == "list":
            _print(proposals.list_proposals(ws)); return 0
        if not args.proposal_id:
            print("proposal_id required", file=sys.stderr); return 2
        result = proposals.decide(ws, args.proposal_id, args.action == "approve")
        _print(result); return 0 if result["ok"] else 1
    if args.cmd == "mcp":
        serve(ws); return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
