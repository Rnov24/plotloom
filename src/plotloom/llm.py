"""OpenAI-compatible LLM gateway (FR-036/056), stdlib only.

Configuration comes from the environment, never from the repo:
  PLOTLOOM_LLM_BASE_URL   e.g. https://openrouter.ai/api/v1
  PLOTLOOM_LLM_API_KEY
  PLOTLOOM_LLM_MODEL      default model
  PLOTLOOM_LLM_MODEL_<ROLE>  per-role override (CONSOLIDATOR,
                               CRITIC, WRITER) for heterogeneous routing

The transport is injectable so tests run against a fake model and
the deterministic validation around the LLM is what gets verified.
Without configuration the client refuses; it never fakes a result.
"""
from __future__ import annotations

import json
import os
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROLE_TEMPERATURES = {"chief_author": 0.15, "architect": 0.25,
                     "character": 0.3, "writer": 0.45,
                     "prose_stylist": 0.5, "line_editor": 0.15,
                     "consolidator": 0.1, "critic": 0.1, "qa": 0.05}


class LLMNotConfigured(RuntimeError):
    pass


class LLMError(RuntimeError):
    pass


class LLMClient:
    def __init__(self, base_url=None, api_key=None, model=None, transport=None,
                 telemetry_path=None):
        self.base_url = (base_url or os.environ.get(
            "PLOTLOOM_LLM_BASE_URL", "")).rstrip("/")
        self.api_key = api_key or os.environ.get("PLOTLOOM_LLM_API_KEY", "")
        self.model = model or os.environ.get("PLOTLOOM_LLM_MODEL", "")
        self.transport = transport  # callable(payload: dict) -> dict
        self.telemetry_path = telemetry_path or os.environ.get(
            "PLOTLOOM_TELEMETRY_PATH", "")
        self.spent_usd = 0.0

    def configured(self) -> bool:
        """True when an LLM transport or endpoint+key+model exists."""
        return bool(self.transport or (self.base_url and self.api_key and self.model))

    def model_for(self, role: str) -> str:
        """Model id for a role (per-role env override wins)."""
        return os.environ.get(f"PLOTLOOM_LLM_MODEL_{role.upper()}",
                              self.model)

    def chat(self, role: str, system: str, user: str,
             json_mode: bool = True) -> str:
        """One chat completion; json_mode=False for unconstrained prose."""
        if not self.configured():
            raise LLMNotConfigured(
                "no LLM configured: set PLOTLOOM_LLM_BASE_URL, "
                "PLOTLOOM_LLM_API_KEY, PLOTLOOM_LLM_MODEL")
        payload = {
            "model": self.model_for(role),
            "temperature": ROLE_TEMPERATURES.get(role, 0.2),
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        budget = float(os.environ.get("PLOTLOOM_MAX_BUDGET_USD", "0") or 0)
        if budget and self.spent_usd >= budget:
            raise LLMError(
                f"PLOTLOOM_MAX_BUDGET_USD {budget} reached "
                f"(spent {self.spent_usd:.4f}); Tier 2 interrupt")
        started = time.monotonic()
        if self.transport:
            data = self.transport(payload)
        else:
            req = urllib.request.Request(
                f"{self.base_url}/chat/completions",
                data=json.dumps(payload).encode(),
                headers={"Content-Type": "application/json",
                         "Authorization": f"Bearer {self.api_key}"})
            try:
                with urllib.request.urlopen(req, timeout=180) as resp:
                    data = json.loads(resp.read())
            except Exception as e:
                raise LLMError(f"LLM request failed: {e}") from e
        self._telemetry(role, data, started)
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as e:
            raise LLMError(f"unexpected LLM response shape: {data!r:.200}") from e

    def chat_text(self, role: str, system: str, user: str) -> str:
        """Unconstrained Markdown prose (REV-01: no JSON wrapper)."""
        return self.chat(role, system, user, json_mode=False)

    def _telemetry(self, role, data, started):
        usage = (data or {}).get("usage") or {}
        if not usage:
            return
        cost = float(usage.get("cost", 0) or 0)
        self.spent_usd += cost
        if not self.telemetry_path:
            return
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "role": role, "model": self.model_for(role),
            "prompt_tokens": usage.get("prompt_tokens"),
            "cached_tokens": (usage.get("prompt_tokens_details") or {})
                             .get("cached_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "latency_ms": round((time.monotonic() - started) * 1000),
            "cost_usd": cost,
        }
        path = Path(self.telemetry_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")

    def chat_json(self, role: str, system: str, user: str) -> dict:
        """Chat completion parsed as a JSON object (fences tolerated)."""
        text = self.chat(role, system, user)
        # Tolerate code fences, reject everything else non-JSON.
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            cleaned = cleaned[cleaned.find("\n") + 1:] if "\n" in cleaned else cleaned
        try:
            out = json.loads(cleaned)
        except json.JSONDecodeError as e:
            raise LLMError(f"LLM did not return JSON: {e}: {text[:200]!r}") from e
        if not isinstance(out, dict):
            raise LLMError("LLM JSON must be an object")
        return out
