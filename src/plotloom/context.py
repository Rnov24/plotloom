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
    if type(max_tokens) is not int or max_tokens < 1:
        raise ValueError("Context budget must be a positive integer")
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
              if not c["path"].endswith(("state-ledger.json", "obligations.json"))
              and "/planning/" not in c["path"]
              and (not before_scene or (
                   coord_key(c["coordinate"]) < coord_key(before_scene)
                   and not re.search(r"-round\d+\.md$", c["path"])))]
    chunks.sort(key=lambda c: coord_key(c["coordinate"]))  # chronological

    tail = previous_scene_tail(root, at, tail_scenes, before_scene)
    if tail and before_scene:
        tail = "## Previous scene ending (manuscript context)\n" + tail
    book = book_of(at)
    chapter = at.split("/")[1] if "/" in at else ""
    item_lines = []
    # Restrict automatic item context to objects held by this POV.
    seen_items = set()
    for item in ledger.get("item_states", []):
        if item["item_id"] in seen_items:
            continue
        seen_items.add(item["item_id"])
        state = item_state_at(ledger, item["item_id"], at)
        if state and state.get("holder_id") == pov_character_id:
            item_lines.append(f"- {item['item_id']}: {state.get('state')} "
                              f"(holder {state.get('holder_id', '?')})")
    # Payoff plans stay with the planner. Local cues come from the scene spec.
    scratch = root / f".harness/scratchpad-{book}-{chapter}.md"
    scratch_text = scratch.read_text(encoding="utf-8") if scratch.exists() else ""
    dynamic = "\n\n".join(x for x in [
        ("## Active key items\n" + "\n".join(item_lines)) if item_lines else "",
        ("## Intra-chapter scratchpad\n" + scratch_text) if scratch_text else "",
    ] if x)
    anchor = (f"You are writing as {pov_character_id} at {at}. Stay inside "
              f"what they know and perceive; never narrate withheld facts, "
              f"never break their voice prohibitions, and let subtext "
              f"carry what they cannot say aloud.")

    # Reserve the latest action before allocating space to older references.
    beliefs_section = f"## What {pov_character_id} holds at {at}\n{belief_text}"
    fixed = "\n\n".join(filter(None, [prefix, beliefs_section, dynamic]))
    available = max_tokens * 4 - len(fixed)
    if available < 0:
        raise ValueError("Context budget too small for required POV state")
    if len(tail) + 2 > available:
        tail = tail[-(available - 2):] if available > 2 else ""
    available -= len(tail) + 2 if tail else 0
    selected = []
    for chunk in reversed(chunks):
        passage = f"{chunk['header']}\n{chunk['text']}"
        if len(passage) + 2 <= available:
            selected.append((chunk["chunk_id"], passage))
            available -= len(passage) + 2
    selected.reverse()
    text = "\n\n".join(filter(None, [fixed, *(p for _, p in selected), tail]))
    return {
        "pov": pov_character_id, "at": at,
        "prefix_sha256": hashlib.sha256(prefix.encode()).hexdigest(),
        "estimated_tokens": estimate_tokens(text),
        "max_tokens": max_tokens,
        "belief_facts": [b["fact_id"] for b in beliefs],
        "retrieved_chunks": [key for key, _ in selected],
        "user_turn_anchor": anchor,
        "context": text,
    }


def previous_scene_tail(root: Path, at: str, n: int, before_scene: str | None = None) -> str:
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
