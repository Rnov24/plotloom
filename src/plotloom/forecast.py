"""100-Endings forecaster (FR-046), LLM-backed, advisory telemetry.

Samples N continuations at a checkpoint and reports how often the
model reaches for premature closure. Refuses without an LLM; never
presented as a quality score.
"""
from __future__ import annotations

from pathlib import Path

from .frontmatter import read_markdown
from .llm import LLMClient

SYSTEM = """Continue this story briefly. Return ONLY JSON:
{"ending": "<2-3 sentence continuation>", "closes_arc": true|false}
closes_arc is true only if your continuation resolves the central
conflict or ends the story."""


def forecast_endings(root: Path, scene_rel: str, samples: int = 20,
                     client: LLMClient | None = None) -> dict:
    """Sample continuations; report premature-closure rate."""
    client = client or LLMClient()
    _, body = read_markdown(Path(root) / scene_rel)
    tail = body[-3000:]
    closed = 0
    for _ in range(samples):
        out = client.chat_json("critic", SYSTEM, f"Story so far:\n{tail}")
        if out.get("closes_arc"):
            closed += 1
    rate = closed / samples if samples else 0
    return {"ok": True, "samples": samples, "premature_closure_rate": rate,
            "warning": rate > 0.45,
            "note": "Advisory telemetry (100-Endings); PRD provisional "
                    "budget is 20 fast-model samples at act boundaries."}
