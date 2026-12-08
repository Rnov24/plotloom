#!/usr/bin/env python3
"""Synthetic scale validation: 50,000 words through the full stack.

Generates a templated novel workspace (100 scenes x ~500 words),
then measures lint, index build, hybrid search, POV context,
CED audit, DOME, and export. This validates performance and gate
behavior at Phase 1 exit scale. It does NOT validate literary
quality: the prose is synthetic and labelled as such.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from plotloom.audit import ced_audit, dome_check  # noqa: E402
from plotloom.context import assemble  # noqa: E402
from plotloom.export import export_all  # noqa: E402
from plotloom.indexer import build_index  # noqa: E402
from plotloom.lint import lint_workspace  # noqa: E402
from plotloom.retrieval import hybrid_search  # noqa: E402
from plotloom.scaffold import init_workspace  # noqa: E402

SENTENCES = [
    "Elena walked the quay before the lamps were lit",
    "The harbor ledger lay open on the clerk's desk",
    "Tomas counted the crates twice and said nothing",
    "Ivo Pell stamped the manifest without looking up",
    "The tide carried rope, tar, and somebody's lost glove",
    "She wrote the number in her notebook and underlined it",
    "A gull settled on the bollard and watched them work",
    "The warehouse door complained on its hinge again",
]


def scene_text(index: int, words: int = 500) -> str:
    out, count = [], 0
    turn = index
    while count < words:
        sentence = SENTENCES[turn % len(SENTENCES)]
        out.append(sentence + ".")
        count += len(sentence.split())
        turn += 1
        if len(out) % 6 == 0:
            out.append("\n")
    return " ".join(out)


def run(root: Path, chapters: int = 20, scenes_per_chapter: int = 5,
        words_per_scene: int = 500) -> dict:
    root = Path(root)
    init_workspace(root, "Scale Validation (synthetic)")
    total_words = 0
    for ch in range(1, chapters + 1):
        for sc in range(1, scenes_per_chapter + 1):
            idx = (ch - 1) * scenes_per_chapter + sc
            text = scene_text(idx, words_per_scene)
            total_words += len(text.split())
            path = (root / f"books/book-01/raw/ch-{ch:02d}"
                    / f"sc-{sc:02d}-scene-{idx:03d}.md")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                f"---\nid: sc-{sc:02d}-scene-{idx:03d}\ntype: scene\n"
                f"status: accepted\n---\n{text}\n", encoding="utf-8")
    timings = {}

    def timed(name, fn):
        start = time.monotonic()
        result = fn()
        timings[name] = round(time.monotonic() - start, 3)
        return result

    lint = timed("lint", lambda: lint_workspace(root))
    index = timed("index", lambda: build_index(root))
    hits = timed("hybrid_search", lambda: hybrid_search(
        root, "harbor ledger clerk", until="book-01/ch-10", limit=5))
    ctx = timed("context", lambda: assemble(
        root, "char-protagonist", "book-01/ch-10",
        query="harbor ledger"))
    ced = timed("ced_audit", lambda: ced_audit(root))
    dome = timed("dome", lambda: dome_check(root))
    export = timed("export", lambda: export_all(root))
    return {
        "synthetic": True,
        "chapters": chapters,
        "scenes": chapters * scenes_per_chapter,
        "total_words": total_words,
        "lint_ok": lint["ok"], "lint_errors": lint["errors"],
        "index_chunks": index.get("chunks"),
        "search_hits": len(hits),
        "context_tokens": ctx["estimated_tokens"],
        "ced_per_10k": ced["ced_per_10k"], "ced_ok": ced["ok"],
        "dome_ok": dome["ok"],
        "export_words": export.get("words"),
        "timings_seconds": timings,
    }


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else \
        Path(__file__).parent / "scale-validation-run"
    print(json.dumps(run(target), indent=2))
