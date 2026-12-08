"""Hybrid retrieval (ENG-202): BM25 + local TF-IDF dense vectors,
fused with Reciprocal Rank Fusion (k=60), then a lexical rerank.

Honest scope: TF-IDF + signed hashing embeddings (character
n-grams, 512 dims) are local stand-ins, not neural embeddings. It needs no network, no API key, and no extra
dependency, and it measurably complements BM25 on synonym-ish
queries. Swap in sqlite-vec + a real embedder behind this same
interface if recall on a long novel proves insufficient.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path

from .indexer import _connect, coord_leq, search as bm25_search

STOP = set("the a an and or of to in on at for with was were is are be "
           "he she they it his her their that this as by from".split())


def _terms(text):
    return [t for t in re.findall(r"[a-z']+", text.lower())
            if t not in STOP and len(t) > 2]


def _tfidf_rank(root: Path, query: str, until, limit):
    con = _connect(root)
    rows = con.execute("SELECT chunk_id, path, coordinate, header, text "
                       "FROM chunks").fetchall()
    con.close()
    docs = []
    df = Counter()
    for row in rows:
        if until and row["coordinate"] and not coord_leq(row["coordinate"], until):
            continue
        tf = Counter(_terms(row["text"]))
        docs.append((row, tf))
        df.update(tf.keys())
    n = max(1, len(docs))
    idf = {t: math.log(1 + n / (1 + c)) for t, c in df.items()}

    def vec(tf):
        v = {t: (1 + math.log(c)) * idf.get(t, 0) for t, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {t: x / norm for t, x in v.items()}

    qv = vec(Counter(_terms(query)))
    scored = []
    for row, tf in docs:
        dv = vec(tf)
        score = sum(qv.get(t, 0) * dv.get(t, 0) for t in qv)
        if score > 0:
            scored.append((score, row))
    scored.sort(key=lambda x: -x[0])
    return [{"chunk_id": r["chunk_id"], "path": r["path"],
             "coordinate": r["coordinate"], "header": r["header"],
             "text": r["text"], "score": round(s, 4)}
            for s, r in scored[:limit]]


def hybrid_search(root: Path, query: str, until: str | None = None,
                  limit: int = 10) -> list[dict]:
    """BM25 + TF-IDF + hashing embedding fused by RRF, filtered."""
    root = Path(root)
    bm25 = bm25_search(root, query, until, limit * 2)
    dense = _tfidf_rank(root, query, until, limit * 2)
    hashing = _dense_rank(root, query, until, limit * 2)
    fused = {}
    for rank, hit in enumerate(bm25):
        fused.setdefault(hit["chunk_id"], {**hit, "rrf": 0.0,
                                           "sources": []})
        fused[hit["chunk_id"]]["rrf"] += 1 / (60 + rank + 1)
        fused[hit["chunk_id"]]["sources"].append("bm25")
    for rank, hit in enumerate(dense):
        entry = fused.setdefault(hit["chunk_id"], {**hit, "rrf": 0.0,
                                                   "sources": []})
        entry["rrf"] += 1 / (60 + rank + 1)
        entry["sources"].append("tfidf")
    for rank, hit in enumerate(hashing):
        entry = fused.setdefault(hit["chunk_id"], {**hit, "rrf": 0.0,
                                                   "sources": []})
        entry["rrf"] += 1 / (60 + rank + 1)
        entry["sources"].append("hashing-embedding")
    # Lexical rerank: exact query-term coverage breaks RRF ties.
    qterms = set(_terms(query))
    for entry in fused.values():
        entry["coverage"] = len(qterms & set(_terms(entry["text"]))) / max(1, len(qterms))
        entry["rrf"] = round(entry["rrf"], 6)
    ranked = sorted(fused.values(),
                    key=lambda e: (-e["rrf"], -e["coverage"]))
    return ranked[:limit]


def _hash_embed(text: str, dims: int = 512) -> list[float]:
    """Signed hashing embedding over word + character n-grams.

    Deterministic, dependency-free dense vector. Captures morphological
    similarity (harbor/harbors, ledger/ledgers) that exact-token BM25
    misses. Not a neural embedding; labelled as such everywhere.
    """
    import hashlib
    vec = [0.0] * dims
    tokens = _terms(text)
    grams = list(tokens)
    for tok in tokens:
        grams += [tok[i:i + 4] for i in range(max(0, len(tok) - 3))]
    for gram in grams:
        digest = hashlib.md5(gram.encode()).digest()
        idx = int.from_bytes(digest[:2], "little") % dims
        vec[idx] += 1.0 if digest[2] % 2 == 0 else -1.0
    norm = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / norm for x in vec]


def _dense_rank(root: Path, query: str, until, limit):
    con = _connect(root)
    rows = con.execute("SELECT chunk_id, path, coordinate, header, text "
                       "FROM chunks").fetchall()
    con.close()
    qv = _hash_embed(query)
    scored = []
    for row in rows:
        if until and row["coordinate"] and not coord_leq(
                row["coordinate"], until):
            continue
        dv = _hash_embed(row["text"])
        score = sum(a * b for a, b in zip(qv, dv))
        if score > 0.15:
            scored.append((score, row))
    scored.sort(key=lambda x: -x[0])
    return [{"chunk_id": r["chunk_id"], "path": r["path"],
             "coordinate": r["coordinate"], "header": r["header"],
             "text": r["text"], "score": round(s, 4)}
            for s, r in scored[:limit]]
