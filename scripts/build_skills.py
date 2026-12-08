#!/usr/bin/env python3
"""Regenerate the committed skills/ tree from the package source."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from plotloom.installer import skill_tree

root = Path(__file__).parent.parent / "skills"
for rel, text in skill_tree().items():
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
print(f"wrote {len(skill_tree())} files to {root}")
