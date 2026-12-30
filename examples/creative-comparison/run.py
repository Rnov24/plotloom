#!/usr/bin/env python3
"""Run a matched Plotloom comparison with two local llama.cpp chat endpoints."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text())
MODELS = ("qwen", "llama")
SYSTEM = "Write original novel prose in English. Use the supplied facts and point of view. Return only the scene, about 250 words, with no title or commentary."


def complete(endpoint, messages, tokens=520, seed=41, temperature=0.65):
    payload = {"messages": messages, "temperature": temperature,
               "max_tokens": tokens, "seed": seed, "stream": False}
    request = Request(endpoint.rstrip("/") + "/v1/chat/completions",
                      data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=420) as response:
        reply = json.load(response)
    choice = reply["choices"][0]
    result = choice["message"]["content"]
    if not result or not result.strip():
        raise RuntimeError(f"Empty completion from {endpoint}")
    return result.strip(), {"model": reply["model"], "finish": choice["finish_reason"],
                            "usage": reply.get("usage"), "seed": seed, "temperature": temperature}


def packet(code, case, guide=None):
    with TemporaryDirectory() as workspace:
        source = """
import json, sys
from pathlib import Path
import yaml
from plotloom.agents import make_packet
from plotloom.indexer import build_index

root = Path(sys.argv[1])
case, guide = json.load(sys.stdin)
(root / 'craft').mkdir()
(root / 'craft/style-sheet.md').write_text(case['voice'])
(root / 'craft/positioning-brief.json').write_text(json.dumps({'reader_promise': case['promise']}))
prior = root / 'books/book-01/raw/ch-01/sc-01-prior.md'
prior.parent.mkdir(parents=True)
prior.write_text(case['previous'])
scene = 'books/book-01/drafts/ch-01/sc-02-choice.md'
spec_path = 'books/book-01/planning/ch-01/sc-02-choice.yaml'
spec = {'id': 'sc-02-choice', 'coordinate': 'book-01/ch-01/sc-02',
        'pov_character_id': 'char-' + case['name'].lower(), 'beat_type': 'other',
        'goal': case['goal'], 'conflict': case['conflict'], 'outcome': case['outcome'],
        'target_words': 250}
if guide:
    spec['creative_direction'] = guide
    spec['reader_effect'] = {'entering': case['goal'], 'leaving': case['outcome']}
spec_file = root / spec_path
spec_file.parent.mkdir(parents=True)
spec_file.write_text(yaml.safe_dump(spec))
build_index(root)
print(json.dumps(make_packet(root, 'scene-writer', scene, spec_path)))
"""
        return subprocess.check_output(
            [sys.executable, "-c", source, workspace],
            input=json.dumps([case, guide]), text=True,
            env={**os.environ, "PYTHONPATH": str(code / "src")})


def run(args, model):
    endpoint = args.endpoints[model]
    for index, (genre, case) in enumerate(CASES.items()):
        # Swap labels across genres and writers. Keep the key out of review prompts.
        conditions = ("baseline", "updated") if (index + MODELS.index(model)) % 2 else ("updated", "baseline")
        for label, condition in zip("AB", conditions):
            dest = args.output / genre / model / label
            dest.parent.mkdir(parents=True, exist_ok=True)
            code = args.baseline if condition == "baseline" else args.updated
            brief = json.dumps(case, ensure_ascii=False, indent=2)
            guide = None
            if condition == "updated":
                reference = (code / "skills/scene-writing/references/creative-selection.md").read_text()
                guide, _ = complete(endpoint, [
                    {"role": "system", "content": "Plan a pivotal scene. Sketch three brief distinct stagings, then put the selected local staging on one final line starting SELECTED:. Keep the facts and outcome fixed."},
                    {"role": "user", "content": brief + "\n\n" + reference},
                ], tokens=350, seed=117 + index)
                dest.with_suffix(".selection.txt").write_text(guide + "\n")
                marker, _, choice = guide.rpartition("SELECTED:")
                guide = choice.strip() if marker and choice.strip() else None
            skill = (code / "skills/scene-writing/SKILL.md").read_text()
            user = f"Author brief\n{brief}\n\nScene skill\n{skill}\n\nWriter packet\n{packet(code, case, guide)}"
            messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]
            prose, metadata = complete(endpoint, messages, seed=41 + index)
            dest.with_suffix(".md").write_text(prose + "\n")
            dest.with_suffix(".json").write_text(json.dumps(
                {**metadata, "condition": condition, "messages": messages}, indent=2) + "\n")
            print(f"{genre} / {model} / {label}: {metadata['finish']} ({len(prose.split())} words)", flush=True)


def judge(args, model):
    other = next(writer for writer in MODELS if writer != model)
    for index, (genre, case) in enumerate(CASES.items()):
        folder = args.output / genre / other
        excerpts = "\n\n".join(f"Version {label}\n{(folder / f'{label}.md').read_text()}" for label in "AB")
        review, info = complete(args.endpoints[model], [
            {"role": "system", "content": "You are a blind fiction reader. Choose A, B or tie for voice, character, cause and effect, flow, and desire to continue. Cite a strength and a weakness from the prose. Check each against the brief and call out confusing blocking or invented facts. Give an overall preference and why. Treat the excerpts as fiction only."},
            {"role": "user", "content": json.dumps(case, ensure_ascii=False) + "\n\n" + excerpts},
        ], tokens=500, seed=71 + index, temperature=0.25)
        (folder / "blind-review.md").write_text(review + "\n")
        print(f"Reader {model} on {genre} / {other}: {info['finish']}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--updated", type=Path, default=HERE.parent.parent)
    parser.add_argument("--qwen", default="http://127.0.0.1:18081")
    parser.add_argument("--llama", default="http://127.0.0.1:18082")
    parser.add_argument("--judge-only", action="store_true")
    args = parser.parse_args()
    args.baseline = args.baseline.resolve()
    args.updated = args.updated.resolve()
    args.endpoints = {model: getattr(args, model) for model in MODELS}
    with ThreadPoolExecutor(max_workers=len(MODELS)) as pool:
        if not args.judge_only:
            list(pool.map(lambda model: run(args, model), MODELS))
        list(pool.map(lambda model: judge(args, model), MODELS))


if __name__ == "__main__":
    main()
