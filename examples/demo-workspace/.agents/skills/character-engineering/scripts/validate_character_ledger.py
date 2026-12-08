#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Deterministic checker for character-engineering (SKL-002).

Usage: validate_character_ledger.py <file> [--dry-run]
Prints JSON to stdout; exit 0 = pass, 1 = fail, 2 = usage error.
"""
import json, sys
from pathlib import Path


def main(argv):
    args = [a for a in argv[1:] if a != "--dry-run"]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if args else 2
    p = Path(args[0])
    problems = []
    if not p.exists():
        problems.append(f"missing file: {p}")
    else:
        text = p.read_text(encoding="utf-8", errors="replace")
        if not text.strip():
            problems.append("file is empty")
        if p.suffix == ".json":
            try:
                json.loads(text)
            except json.JSONDecodeError as e:
                problems.append(f"invalid JSON: {e}")
    print(json.dumps({"skill": "SKL-002", "file": str(p), "ok": not problems,
                       "problems": problems}))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
