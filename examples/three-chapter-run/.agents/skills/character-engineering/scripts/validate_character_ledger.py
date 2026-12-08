#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["plotloom"]
# ///
"""Deterministic checker for character-engineering (SKL-002).

Usage: validate_character_ledger.py <file> [--workspace WS] [--spec SPEC] [--before FILE] [--dry-run]
Prints JSON; exit 0 pass, 1 schema/runtime, 2 usage, 3 domain violation.
Delegates to plotloom.validators so the skill gate and the CLI
gate are the same code.
"""
import json, sys
from pathlib import Path


def main(argv):
    args, kw, dry = [], {}, False
    it = iter(argv[1:])
    for a in it:
        if a in ("--workspace", "--spec", "--before", "--obligations"):
            kw[a[2:]] = next(it, None)
        elif a == "--dry-run":
            dry = True
        else:
            args.append(a)
    if dry:
        print(json.dumps({"skill": "SKL-002", "ok": True, "dry_run": True}))
        return 0
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if args else 2
    try:
        from plotloom.validators import VALIDATORS
    except ImportError:
        print(json.dumps({"skill": "SKL-002", "ok": False,
                           "problems": ["plotloom not installed"]}))
        return 1
    ws = kw.pop("workspace", ".")
    try:
        result = VALIDATORS["SKL-002"](Path(ws), Path(args[0]), kw)
    except Exception as e:
        print(json.dumps({"skill": "SKL-002", "ok": False,
                           "problems": [str(e)]}))
        return 1
    print(json.dumps(result))
    return 0 if result["ok"] else 3


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
