"""Groq provider — fast + generous free tier. Recommended hackathon default."""
from __future__ import annotations

from typing import Optional

from app.services.ai.base import LLMProvider, Message


class GroqProvider(LLMProvider):
    name = "groq"

    def __init__(self, model: str, api_key: Optional[str]):
        super().__init__(model)
        self.api_key = api_key
        self._client = None

    def is_available(self) -> bool:
        return bool(self.api_key)

    def _get_client(self):
        if self._client is None:
            from groq import Groq

            self._client = Groq(api_key=self.api_key)
        return self._client

    def chat(
        self, messages: list[Message], temperature: float = 0.4, max_tokens: int = 1024
    ) -> str:
        client = self._get_client()
        resp = client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return (resp.choices[0].message.content or "").strip()
