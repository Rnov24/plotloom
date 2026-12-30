"""Run a paired scene continuation against two local llama.cpp servers."""
import ast
import json
import runpy
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from plotloom.agents import make_packet
from plotloom.scaffold import init_workspace

HERE = Path(__file__).resolve().parent
complete = runpy.run_path(str(HERE.parent / "creative-comparison/run.py"))["complete"]
baseline = subprocess.check_output(
    ["git", "show", "fac01fa:src/plotloom/craft.py"], cwd=HERE, text=True)
old = {node.targets[0].id: ast.literal_eval(node.value)
       for node in ast.parse(baseline).body if isinstance(node, ast.Assign)}
spec = {
    "id": "sc-02-door", "coordinate": "book-01/ch-01/sc-02",
    "pov_character_id": "char-elena", "beat_type": "escalation",
    "goal": "Elena wants to inspect the dues ledger for her brother's boat.",
    "conflict": "Pell refuses entry. Fishermen queue behind her.",
    "outcome": "Pell admits Elena alone and shuts the door. The ledger stays closed.",
    "value_shift": {"before": "refusal", "after": "conditional access"},
    "performance": [{"character": "Pell", "tactic": "Answer through the locked door.",
                     "pressure": "Elena reads the disputed charge aloud.",
                     "response": "Admit her before the queue hears more."}],
}


def run(model, port):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        init_workspace(root)
        folder = root / "books/book-01/drafts/ch-01"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "sc-01-arrival.md").write_text(
            "Elena knocked on the locked dues office door. Through the glass "
            "she saw Pell look up from his desk. Pell turned the lamp out.")
        (root / "spec.json").write_text(json.dumps(spec))
        packet = make_packet(root, "scene-writer", str(folder.relative_to(root) / "sc-02-door.md"),
                             "spec.json")
        tail = packet["context_pack"].split("## Previous scene ending")[-1]
        for version in ("before", "after"):
            local = dict(packet["scene_spec"])
            steps = packet["drafting_steps"]
            if version == "before":
                local.pop("performance")
                local.pop("value_shift")
                steps = [*old["DRAFTING_STEPS"], old["CONTINUATION"]]
            messages = [
                {"role": "system", "content": "\n".join(steps)},
                {"role": "user", "content": f"Previous ending {tail}\n{json.dumps(local)}\n"
                 "Continue in close third person past tense, about 120 words. Return prose only."}]
            prose, meta = complete(f"http://127.0.0.1:{port}", messages, tokens=350)
            (HERE / f"{model}-{version}.md").write_text(prose + "\n")
            print(model, version, meta, flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run, ("qwen", "llama"), (8261, 8262)))
