"""Local Ollama provider — no API key, runs fully offline. Great fallback."""
from __future__ import annotations

import httpx

from app.services.ai.base import LLMProvider, Message


class OllamaProvider(LLMProvider):
    name = "ollama"

    def __init__(self, model: str, base_url: str):
        super().__init__(model)
        self.base_url = base_url.rstrip("/")

    def is_available(self) -> bool:
        try:
            r = httpx.get(f"{self.base_url}/api/tags", timeout=2.0)
            return r.status_code == 200
        except Exception:
            return False

    def chat(
        self, messages: list[Message], temperature: float = 0.4, max_tokens: int = 1024
    ) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens},
        }
        r = httpx.post(f"{self.base_url}/api/chat", json=payload, timeout=120.0)
        r.raise_for_status()
        data = r.json()
        return (data.get("message") or {}).get("content", "").strip()
