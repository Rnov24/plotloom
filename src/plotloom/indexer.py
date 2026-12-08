"""Disposable WAL SQLite index (ENG-104, FR-020/021/025/026).

Derived state only: delete .index/ and rebuild deterministically.
FTS5 BM25 search with a hard coordinate filter (no future chapters).
sqlite-vec is optional in the PRD; when unavailable we run FTS5-only,
which is the documented fallback. Dense retrieval is therefore NOT
claimed here (see IMPLEMENTATION_STATUS.md).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from pathlib import Path

from .frontmatter import read_markdown, wiki_links
from .lint import SKIP_DIRS

COORD_RE = re.compile(r"(book-\d{2})(?:/(ch-\d{2}))?(?:/(sc-\d{2}))?")

SCHEMA = """
CREATE TABLE files (path TEXT PRIMARY KEY, id TEXT, type TEXT, status TEXT,
                    coordinate TEXT, sha256 TEXT, words INTEGER);
CREATE TABLE chunks (chunk_id TEXT PRIMARY KEY, path TEXT, coordinate TEXT,
                     header TEXT, text TEXT);
CREATE VIRTUAL TABLE chunks_fts USING fts5(chunk_id UNINDEXED, text);
CREATE TABLE bitemporal_facts (fact_id TEXT, statement TEXT, story_valid_from TEXT,
                               story_valid_to TEXT, tx_recorded_from TEXT,
                               tx_recorded_to TEXT, source_chunk_id TEXT);
CREATE TABLE beliefs (char_id TEXT, fact_id TEXT, status TEXT, learned_at TEXT,
                      source_chunk_id TEXT);
CREATE TABLE reveals (fact_id TEXT, revealed_at TEXT);
CREATE TABLE item_ledger (item_id TEXT, state TEXT, at TEXT, holder_id TEXT);
CREATE TABLE dependency_edges (src TEXT, dst TEXT);
"""


def book_of(coord_or_path: str) -> str:
    """Extract book-NN from a coordinate or path; default book-01."""
    import re as _re
    m = _re.search(r"book-\d+", str(coord_or_path))
    return m.group(0) if m else "book-01"


def coordinate_of(rel: str) -> str:
    # Labels may be separated by tier dirs: books/book-01/raw/ch-02/sc-01-x.md
    """Story coordinate (book/ch/sc) encoded in a workspace path."""
    parts = []
    for label in ("book", "ch", "sc"):
        m = re.search(rf"(?:^|/)({label}-\d{{2}})(?:/|-|$)", rel)
        if m:
            parts.append(m.group(1))
    return "/".join(parts)


def coord_leq(coord: str, until: str) -> bool:
    """coord <= until, comparing only the depth `until` specifies.

    until=book-01/ch-02 includes book-01/ch-02/sc-99 (whole chapter).
    """
    depth = len([p for p in (until or "").split("/") if p])
    return coord_key(coord)[:depth] <= coord_key(until)[:depth]


def coord_key(coord: str) -> tuple:
    """Sortable key: book-01/ch-05/sc-02 -> (1, 5, 2). Missing = 0."""
    parts = []
    for label in ("book", "ch", "sc"):
        m = re.search(rf"{label}-(\d+)", coord or "")
        parts.append(int(m.group(1)) if m else 0)
    return tuple(parts)


def _chunks(text: str, size_words: int = 320) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, buf, count = [], [], 0
    for para in paras:
        buf.append(para)
        count += len(para.split())
        if count >= size_words:
            chunks.append("\n\n".join(buf))
            buf, count = [], 0
    if buf:
        chunks.append("\n\n".join(buf))
    return chunks


def build_index(root: Path) -> dict:
    """Rebuild the disposable SQLite index from workspace files."""
    root = Path(root)
    index_dir = root / ".index"
    index_dir.mkdir(exist_ok=True)
    db_path = index_dir / "workspace.sqlite"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    con.execute("PRAGMA journal_mode=WAL")
    con.executescript(SCHEMA)
    n_files = n_chunks = 0
    for path in sorted(root.rglob("*")):
        rel = str(path.relative_to(root))
        if any(p in SKIP_DIRS for p in path.relative_to(root).parts):
            continue
        if not path.is_file() or path.suffix not in (".md", ".json", ".yaml"):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        fm, body = ({}, text)
        if path.suffix == ".md":
            try:
                fm, body = read_markdown(path)
            except Exception:
                body = text
        coord = coordinate_of(rel)
        con.execute("INSERT INTO files VALUES (?,?,?,?,?,?,?)",
                    (rel, fm.get("id"), fm.get("type"), fm.get("status"), coord,
                     hashlib.sha256(text.encode()).hexdigest(), len(body.split())))
        n_files += 1
        for i, chunk in enumerate(_chunks(body)):
            chunk_id = f"{rel}#c{i:03d}"
            header = f"[{coord or 'series'} | {fm.get('id', path.stem)}]"
            con.execute("INSERT INTO chunks VALUES (?,?,?,?,?)",
                        (chunk_id, rel, coord, header, chunk))
            con.execute("INSERT INTO chunks_fts VALUES (?,?)", (chunk_id, chunk))
            n_chunks += 1
        for link in wiki_links(body):
            con.execute("INSERT INTO dependency_edges VALUES (?,?)",
                        (fm.get("id", rel), link))
        if path.name == "state-ledger.json":
            _load_ledger(con, json.loads(text))
    con.commit()
    con.close()
    return {"workspace": str(root), "index": str(db_path),
            "files": n_files, "chunks": n_chunks, "mode": "fts5-only"}


def _load_ledger(con: sqlite3.Connection, data: dict) -> None:
    for f in data.get("facts", []):
        con.execute("INSERT INTO bitemporal_facts VALUES (?,?,?,?,?,?,?)",
                    (f["fact_id"], f["statement"], f["story_valid_from"],
                     f.get("story_valid_to"), f.get("tx_recorded_from"),
                     f.get("tx_recorded_to"), f.get("source_chunk_id")))
    for b in data.get("beliefs", []):
        con.execute("INSERT INTO beliefs VALUES (?,?,?,?,?)",
                    (b["char_id"], b["fact_id"], b["status"],
                     b.get("learned_at"), b.get("source_chunk_id")))
    for r in data.get("reveals", []):
        con.execute("INSERT INTO reveals VALUES (?,?)", (r["fact_id"], r["revealed_at"]))
    for it in data.get("item_states", []):
        con.execute("INSERT INTO item_ledger VALUES (?,?,?,?)",
                    (it["item_id"], it["state"], it["at"], it.get("holder_id")))


def _connect(root: Path) -> sqlite3.Connection:
    db_path = Path(root) / ".index" / "workspace.sqlite"
    if not db_path.exists():
        build_index(root)
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    return con


def search(root: Path, query: str, until: str | None = None, limit: int = 10) -> list[dict]:
    """BM25 search; `until` hard-filters out future coordinates."""
    con = _connect(root)
    terms = re.findall(r"[A-Za-z0-9']+", query)
    if not terms:
        return []
    fts_query = " OR ".join(f'"{t}"' for t in terms)
    rows = con.execute(
        "SELECT c.chunk_id, c.path, c.coordinate, c.header, c.text, "
        "bm25(chunks_fts) AS score FROM chunks_fts "
        "JOIN chunks c ON c.chunk_id = chunks_fts.chunk_id "
        "WHERE chunks_fts MATCH ? ORDER BY score LIMIT ?",
        (fts_query, limit * 4)).fetchall()
    con.close()
    out = []
    for row in rows:
        if until and row["coordinate"] and not coord_leq(row["coordinate"], until):
            continue  # zero future-chapter leaks
        out.append({k: row[k] for k in row.keys()})
        if len(out) >= limit:
            break
    return out


def staleness(root: Path, entity_id: str, depth: int = 3) -> list[str]:
    """Entities that (transitively) depend on `entity_id`, BFS over edges."""
    con = _connect(root)
    seen, frontier = set(), {entity_id}
    for _ in range(depth):
        nxt = set()
        for node in frontier:
            for (src,) in con.execute(
                    "SELECT src FROM dependency_edges WHERE dst = ?", (node,)):
                if src not in seen:
                    nxt.add(src)
        seen |= nxt
        frontier = nxt
        if not frontier:
            break
    con.close()
    return sorted(seen)
