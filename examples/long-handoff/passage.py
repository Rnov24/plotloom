"""Revise a bounded passage, then splice it at an exact unique anchor."""
import argparse
import json
import runpy
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
complete = runpy.run_path(str(HERE.parent / "creative-comparison/run.py"))["complete"]


def run(job):
    name = job["name"]
    source = (HERE / job["source"]).read_text(encoding="utf-8")
    anchor = job["anchor"]
    if source.count(anchor) != 1:
        raise ValueError(f"{name} replacement anchor must occur exactly once")
    port = 8261 if name.startswith("qwen") else 8262
    prose, meta = complete(f"http://127.0.0.1:{port}", [
        {"role": "system", "content": "Write only the requested replacement prose. Past tense."},
        {"role": "user", "content": job["prompt"]}], tokens=180)
    (HERE / f"{name}-replacement.md").write_text(prose + "\n", encoding="utf-8")
    edited = source.replace(anchor, prose, 1)
    (HERE / f"{name}-assembled.md").write_text(edited, encoding="utf-8")
    print(name, len(edited.split()), meta, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", action="append")
    args = parser.parse_args()
    jobs = [job for job in json.loads((HERE / "passages.json").read_text())
            if not args.name or job["name"] in args.name]
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run, jobs))
