"""Paired local-model test of two physical handoffs."""
import argparse
import json
import runpy
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from plotloom.agents import make_packet

HERE = Path(__file__).resolve().parent
complete = runpy.run_path(str(HERE.parent / "creative-comparison/run.py"))["complete"]
cases = json.loads((HERE / "cases.json").read_text())


def run(model, port, variants):
    for case, brief in cases.items():
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "books/book-01/drafts/ch-01"
            folder.mkdir(parents=True)
            (folder / "sc-01-previous.md").write_text(brief["previous"])
            spec = {key: value for key, value in brief.items() if key != "previous"}
            spec.update(id="sc-02-next", coordinate="book-01/ch-01/sc-02",
                        pov_character_id="char-ada" if case == "bakery" else "char-sami",
                        beat_type="other")
            (root / "spec.json").write_text(json.dumps(spec))
            packet = make_packet(root, "scene-writer",
                                 "books/book-01/drafts/ch-01/sc-02-next.md", "spec.json")
        baseline = ("Continue from the last physical action in the preceding text. "
                    "Show the approved outcome on the page.")
        updated = packet["physical_sequence_instruction"]
        for variant in variants:
            guidance = baseline if variant == "before" else updated
            system = "Write 60–100 words of fiction in close third person past tense. No title."
            user = (f"Previous ending: {brief['previous']}\nGoal: {brief['goal']}\n"
                    f"Conflict: {brief['conflict']}\nOutcome: {brief['outcome']}\n"
                    + guidance)
            prose, meta = complete(f"http://127.0.0.1:{port}", [
                {"role": "system", "content": system},
                {"role": "user", "content": user}], tokens=170)
            name = f"{model}-{case}-{variant}"
            (HERE / f"{name}.md").write_text(prose + "\n", encoding="utf-8")
            print(name, meta, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", choices=("before", "after"), action="append")
    args = parser.parse_args()
    variants = args.variant or ["before", "after"]
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(run, model, port, variants)
                for model, port in (("qwen", 8261), ("llama", 8262))]
        for job in jobs:
            job.result()
