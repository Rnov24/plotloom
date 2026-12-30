"""Targeted follow-up for the two observed incomplete outcomes."""
from run import HERE, ThreadPoolExecutor, complete


def repair(model, port):
    instruction = """Rewrite the failed continuation as a complete scene in 90–150 words.
Close third person past tense, Elena's viewpoint. Output only prose.
The lamp is already out. Elena is outside the locked dues office with fishermen
behind her. Start with Pell refusing through the door. Elena needs the dues
ledger for her brother's boat. She starts reading the disputed dues aloud.
Use no invented prices, bribes or fuel dispute. Pell wants privacy.
Show Pell unlocking the door, Elena crossing the threshold alone and Pell
shutting the door on the queue. End inside with the ledger still closed.
An offer to admit Elena is insufficient. Write through the final action."""
    prose, meta = complete(f"http://127.0.0.1:{port}", [
        {"role": "system", "content": "You revise fiction. Follow the editor's brief."},
        {"role": "user", "content": instruction}], tokens=320)
    (HERE / f"{model}-repair.md").write_text(prose + "\n")
    print(model, meta)


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(repair, ("qwen", "llama"), (8261, 8262)))
