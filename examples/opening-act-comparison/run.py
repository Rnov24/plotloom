"""Compare the previous opening instructions with the new guide on two local models."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
complete = runpy.run_path(str(HERE.parent / "creative-comparison/run.py"))["complete"]

OLD = (
    "Before locking the plan, walk through the opening and one major turn. "
    "Show whose routine the reader comes to care about, which world rule "
    "affects their choices, what earlier action makes the turn possible, "
    "and what its aftermath changes. Keep a baseline or attachment beat "
    "before the inciting node unless the author records an opening waiver."
)

def run(args, model, port):
    folder = args.output / model
    folder.mkdir(parents=True, exist_ok=True)
    guide = (ROOT / "skills/plot-architecture/references/opening-act.md").read_text()
    sequence = guide.split("## Plan the sequence\n", 1)[1].split("\nWrite a short chain", 1)[0].strip()
    # Use the execution steps with no worked example for either condition.
    variants = {"old": OLD, "new": OLD + "\n\n" + sequence}
    order = ("old", "new") if model == "qwen" else ("new", "old")
    for label, condition in zip("AB", order):
        messages = [
            {"role": "system", "content": (
                "You write original novel prose. Apply the craft guidance to the "
                "story brief. Begin in the scene. Return only the complete opening, "
                "without a title, notes, or Markdown headings."
            )},
            {"role": "user", "content": (
                (HERE / "brief.md").read_text().strip() + "\n\n" + variants[condition]
                + "\n\nWrite the complete opening now. Let the required final action happen on the page."
            )},
        ]
        prose, metadata = complete(f"http://127.0.0.1:{port}", messages,
                                   tokens=465, seed=83, temperature=0.65)
        (folder / f"{label}.md").write_text(prose + "\n")
        (folder / f"{label}.json").write_text(json.dumps(
            {**metadata, "condition": condition, "words": len(prose.split()),
             "messages": messages}, indent=2) + "\n")
        print(model, label, metadata["finish"], len(prose.split()), flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--qwen-port", type=int, default=18081)
    parser.add_argument("--llama-port", type=int, default=18082)
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=2) as pool:
        qwen = pool.submit(run, args, "qwen", args.qwen_port)
        llama = pool.submit(run, args, "llama", args.llama_port)
        qwen.result()
        llama.result()

if __name__ == "__main__":
    main()
