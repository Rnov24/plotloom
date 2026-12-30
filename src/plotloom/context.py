"""Bounded Tier 0 context assembler (ENG-203, FR-027/028).

Static top prefix (byte-identical across scenes, for provider prefix
caching) + POV belief slice + retrieved chunks (coordinate-filtered,
chronological) + volatile tail. Hard token cap; the prefix is never
trimmed, retrieval is trimmed first.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .epistemic import belief_slice, item_state_at, load_ledger
from .frontmatter import estimate_tokens, read_markdown
from .indexer import book_of, coord_key, coord_leq, search


def static_prefix(root: Path, pov_character_id: str) -> str:
    """Cache-stable context prefix; mutable character state excluded."""
    root = Path(root)
    parts = []
    agents = root / "AGENTS.md"
    if agents.exists():
        parts.append(agents.read_text(encoding="utf-8"))
    invariants = root / "series/locked/world-invariants.json"
    if invariants.exists():
        parts.append("## World invariants\n" + invariants.read_text(encoding="utf-8"))
    char_file = root / "series/bible/characters" / f"{pov_character_id}.md"
    if char_file.exists():
        # REV-04: mutable state stays out of the cacheable prefix.
        import yaml as _yaml
        fm, body = read_markdown(char_file)
        stable = {k: v for k, v in fm.items()
                  if k not in ("state_deltas", "epistemic_ledger")}
        parts.append("## POV character package\n---\n"
                     + _yaml.safe_dump(stable, sort_keys=False)
                     + "---\n" + body)
    return "\n\n".join(parts)


def assemble(root: Path, pov_character_id: str, at: str, query: str = "",
             max_tokens: int = 32000, tail_scenes: int = 1, *,
             before_scene: str | None = None) -> dict:
    """Assemble bounded POV context (prefix, beliefs, dynamic, tail)."""
    root = Path(root)
    prefix = static_prefix(root, pov_character_id)
    ledger = load_ledger(root)
    beliefs = belief_slice(ledger, pov_character_id, at)
    belief_text = "\n".join(
        f"- [{b['status']}] {b['statement']} ({b['fact_id']})" for b in beliefs)

    chunks = search(root, query, until=at, limit=10) if query else []
    # Never retrieve the raw ledger or scene specs into POV context:
    # they contain withheld facts verbatim. Belief slice is the only
    # epistemic channel.
    chunks = [c for c in chunks
              if not c["path"].endswith("state-ledger.json")
              and "/planning/" not in c["path"]
              and (not before_scene or (
                   coord_key(c["coordinate"]) < coord_key(before_scene)
                   and not re.search(r"-round\d+\.md$", c["path"])))]
    chunks.sort(key=lambda c: coord_key(c["coordinate"]))  # chronological

    tail = _tail(root, at, tail_scenes, before_scene)
    if tail and before_scene:
        tail = "## Previous scene ending (manuscript context)\n" + tail
    book = book_of(at)
    chapter = at.split("/")[1] if "/" in at else ""
    item_lines = []
    for item in ledger.get("item_ledger", []):
        state = item_state_at(ledger, item["item_id"], at)
        if state:
            item_lines.append(f"- {item['item_id']}: {state.get('state')} "
                              f"(holder {state.get('holder_id', '?')})")
    obligations = []
    obl_file = root / "series/bible/threads/obligations.json"
    if obl_file.exists():
        import json as _json
        for obl in _json.loads(obl_file.read_text(encoding="utf-8")) \
                .get("obligations", []):
            if obl.get("status") in ("open", "bound") and \
                    coord_leq(obl.get("payoff_window_start", at), at):
                obligations.append(f"- {obl.get('id')}: "
                                   f"{obl.get('description', '')}")
    scratch = root / f".harness/scratchpad-{book}-{chapter}.md"
    scratch_text = scratch.read_text(encoding="utf-8") if scratch.exists() else ""
    dynamic = "\n\n".join(x for x in [
        ("## Active key items\n" + "\n".join(item_lines)) if item_lines else "",
        ("## Open obligations\n" + "\n".join(obligations)) if obligations else "",
        ("## Intra-chapter scratchpad\n" + scratch_text) if scratch_text else "",
    ] if x)
    anchor = (f"You are writing as {pov_character_id} at {at}. Stay inside "
              f"what they know and perceive; never narrate withheld facts, "
              f"never break their voice prohibitions, and let subtext "
              f"carry what they cannot say aloud.")

    sections = [("static_prefix", prefix),
                ("belief_slice", f"## What {pov_character_id} holds at {at}\n{belief_text}"),
                ("dynamic", dynamic),
                ("retrieved", "\n\n".join(f"{c['header']}\n{c['text']}" for c in chunks)),
                ("tail", tail)]
    # Trim retrieval first, then tail; never the prefix or belief slice.
    while sum(estimate_tokens(t) for _, t in sections) > max_tokens:
        for i, (name, text) in enumerate(sections):
            if name in ("retrieved", "tail") and text:
                sections[i] = (name, text[: len(text) // 2])
                break
        else:
            break
    text = "\n\n".join(t for _, t in sections if t)
    return {
        "pov": pov_character_id, "at": at,
        "prefix_sha256": hashlib.sha256(prefix.encode()).hexdigest(),
        "estimated_tokens": estimate_tokens(text),
        "max_tokens": max_tokens,
        "belief_facts": [b["fact_id"] for b in beliefs],
        "retrieved_chunks": [c["chunk_id"] for c in chunks],
        "user_turn_anchor": anchor,
        "context": text,
    }


def _tail(root: Path, at: str, n: int, before_scene: str | None = None) -> str:
    """Verbatim tail of the most recent accepted/draft scenes <= at."""
    if n <= 0:
        return ""
    candidates = {}
    book = book_of(at)
    for base in (f"books/{book}/raw", f"books/{book}/drafts"):
        for path in sorted((root / base).rglob("sc-*.md")):
            if before_scene and re.search(r"-round\d+$", path.stem):
                continue
            rel = str(path.relative_to(root))
            from .indexer import coordinate_of
            coord = coordinate_of(rel)
            if coord and coord_leq(coord, at):
                key = coord_key(coord)
                if before_scene and key >= coord_key(before_scene):
                    continue
                # In writer packets prefer accepted prose at the same coordinate.
                candidates.setdefault((key, "" if before_scene else str(path)), path)
    parts = []
    for _, path in sorted(candidates.items())[-n:]:
        _, body = read_markdown(path)
        parts.append(body[-1600:])  # trailing ~400 words verbatim
    return "\n\n".join(parts)
