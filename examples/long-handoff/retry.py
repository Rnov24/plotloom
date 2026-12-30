"""Second-pass experiments for residual errors, using concise repair briefs."""
import argparse
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
complete = runpy.run_path(str(HERE.parent / "creative-comparison/run.py"))["complete"]

PROMPTS = {
    "qwen-archive": (
        "Continue a scene in Sami's viewpoint, past tense. Aim for 180 words in "
        "three paragraphs of about 60 words each. The sealed envelope lies flat "
        "on the archive desk. Jo already holds out an empty hand. In paragraph "
        "one, Sami leaves the envelope on the desk and asks Jo to keep it sealed. "
        "Use a brief exchange about whether he wants another minute. In paragraph "
        "two, Sami picks up the envelope once, gives it to Jo once, and withdraws "
        "his hands. Only Jo holds it after that. In paragraph three, Jo lays it in "
        "the drawer, pulls her hand clear, and shuts the drawer. The seal is intact. "
        "Give Sami an action or a line after the drawer closes, with both hands empty. "
        "Write all three paragraphs of the scene. Return prose only."
    ),
    "qwen-bakery": (
        "Continue a bakery scene in Ada's viewpoint, past tense. Write three prose "
        "paragraphs of roughly 60 words each. Ada stands outside holding a hot tray "
        "with both hands. Nell has the key. In paragraph one, Ada asks for the door "
        "to be opened. Let a few lines between them show how hard asking is for Ada. "
        "In paragraph two, Nell unlocks and opens the door. Ada carries the tray "
        "inside, supporting it with both hands the whole way. In paragraph three, "
        "Ada sets the tray on the counter once, takes her hands away, and speaks "
        "to Nell. Nell still has the key. Keep the tray on the counter after it lands. "
        "End with a short exchange that makes clear what Nell's help means to Ada. "
        "Return only the complete story scene."
    ),
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=("bakery", "archive"))
    parser.add_argument("model", choices=("qwen", "llama"))
    args = parser.parse_args()
    port = 8261 if args.model == "qwen" else 8262
    prompt = PROMPTS[f"qwen-{args.case}"]
    if args.case == "bakery":
        prompt += " The tray remains level and all the bread stays on it. Nell stays at the doorway."
    prose, meta = complete(f"http://127.0.0.1:{port}", [
        {"role": "system", "content": "Write original fiction in close third person."},
        {"role": "user", "content": prompt}], tokens=350)
    (HERE / f"{args.model}-{args.case}-retry.md").write_text(prose + "\n", encoding="utf-8")
    print(args.case, len(prose.split()), meta)
