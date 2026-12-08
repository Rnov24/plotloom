"""OpenAI-compatible LLM gateway (FR-036/056), stdlib only.

Configuration comes from the environment, never from the repo:
  NOVEL_HARNESS_LLM_BASE_URL   e.g. https://openrouter.ai/api/v1
  NOVEL_HARNESS_LLM_API_KEY
  NOVEL_HARNESS_LLM_MODEL      default model
  NOVEL_HARNESS_LLM_MODEL_<ROLE>  per-role override (CONSOLIDATOR,
                               CRITIC, WRITER) for heterogeneous routing

The transport is injectable so tests run against a fake model and
the deterministic validation around the LLM is what gets verified.
Without configuration the client refuses; it never fakes a result.
"""
from __future__ import annotations

import json
import os
import urllib.request

ROLE_TEMPERATURES = {"consolidator": 0.1, "critic": 0.1, "writer": 0.7}


class LLMNotConfigured(RuntimeError):
    pass


class LLMError(RuntimeError):
    pass


class LLMClient:
    def __init__(self, base_url=None, api_key=None, model=None, transport=None):
        self.base_url = (base_url or os.environ.get(
            "NOVEL_HARNESS_LLM_BASE_URL", "")).rstrip("/")
        self.api_key = api_key or os.environ.get("NOVEL_HARNESS_LLM_API_KEY", "")
        self.model = model or os.environ.get("NOVEL_HARNESS_LLM_MODEL", "")
        self.transport = transport  # callable(payload: dict) -> dict

    def configured(self) -> bool:
        return bool(self.transport or (self.base_url and self.api_key and self.model))

    def model_for(self, role: str) -> str:
        return os.environ.get(f"NOVEL_HARNESS_LLM_MODEL_{role.upper()}",
                              self.model)

    def chat(self, role: str, system: str, user: str) -> str:
        if not self.configured():
            raise LLMNotConfigured(
                "no LLM configured: set NOVEL_HARNESS_LLM_BASE_URL, "
                "NOVEL_HARNESS_LLM_API_KEY, NOVEL_HARNESS_LLM_MODEL")
        payload = {
            "model": self.model_for(role),
            "temperature": ROLE_TEMPERATURES.get(role, 0.2),
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "response_format": {"type": "json_object"},
        }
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
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as e:
            raise LLMError(f"unexpected LLM response shape: {data!r:.200}") from e

    def chat_json(self, role: str, system: str, user: str) -> dict:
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
