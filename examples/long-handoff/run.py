"""Generate matched longer drafts and revise them with Plotloom packets."""
import argparse
import json
import runpy
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from plotloom.agents import make_packet

HERE = Path(__file__).resolve().parent
complete = runpy.run_path(str(HERE.parent / "creative-comparison/run.py"))["complete"]
cases = json.loads((HERE.parent / "physical-sequence/cases.json").read_text())
depth = {
    "bakery": "Ada dislikes needing Nell's help. A pause at the lock tests whether "
              "Ada will ask for help or call it an order. Nell can clear the way "
              "while leaving Ada in charge of the tray. Let Ada register that choice.",
    "archive": "Sami has been keeping the letter within reach for days. He wants "
               "Jo to understand that the seal matters. Jo can offer a moment to "
               "change his mind. Let the drawer closing change what Sami can do next.",
}
SYSTEM = ("Write a complete 180-word scene in close third person past tense. "
          "Use several developed paragraphs. Return only fiction.")


def run(model, port, mode, selected_case):
    for case, brief in cases.items():
        if selected_case and selected_case != case:
            continue
        name = f"{model}-{case}"
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            scene = Path("books/book-01/drafts/ch-01/sc-02-next.md")
            (root / scene).parent.mkdir(parents=True)
            (root / scene.with_name("sc-01-start.md")).write_text(brief["previous"])
            spec = {key: value for key, value in brief.items() if key != "previous"}
            if mode != "before" and case == "archive":
                spec["physical_sequence"]["steps"][0]["preserves"] = ["seal"]
            elif mode != "before":
                spec["physical_sequence"]["steps"][1]["preserves"] = ["key"]
                spec["physical_sequence"]["steps"][1]["action"] = (
                    "Ada keeps both hands on the tray as she crosses. She releases it "
                    "only when the counter supports its weight.")
            spec.update(id="sc-02-next", coordinate="book-01/ch-01/sc-02",
                        pov_character_id="char-ada" if case == "bakery" else "char-sami",
                        beat_type="other", target_words=180)
            (root / "spec.json").write_text(json.dumps(spec))
            user = (f"Previous ending: {brief['previous']}\nGoal: {brief['goal']}\n"
                    f"Conflict: {brief['conflict']}\nOutcome: {brief['outcome']}\n"
                    f"Material to develop: {depth[case]}\n")
            packet = make_packet(root, "scene-writer", str(scene), "spec.json")
            if mode != "before":
                (root / scene).write_text((HERE / f"{name}-before.md").read_text())
                reviews = json.loads((HERE / "reviews.json").read_text())
                review = reviews[name]
                repair = make_packet(root, "scene-writer", str(scene), "spec.json",
                                     problems=review)
                user += f"Draft to revise:\n{repair['current_draft']}\n"
                user += f"Editorial findings: {json.dumps(repair.get('problems_to_fix', []))}\n"
                user += repair.get("length_instruction", "") + "\n"
                user += repair.get("physical_revision_instruction", "") + "\n"
            user += packet["physical_sequence_instruction"]
            prose, meta = complete(f"http://127.0.0.1:{port}", [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": user}], tokens=350)
        (HERE / f"{name}-{mode}.md").write_text(prose + "\n", encoding="utf-8")
        print(name, mode, len(prose.split()), meta, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["before", "after"])
    parser.add_argument("--case", choices=cases)
    parser.add_argument("--model", choices=("qwen", "llama"))
    args = parser.parse_args()
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(run, model, port, args.mode, args.case)
                for model, port in (("qwen", 8261), ("llama", 8262))
                if args.model is None or args.model == model]
        for job in jobs:
            job.result()
