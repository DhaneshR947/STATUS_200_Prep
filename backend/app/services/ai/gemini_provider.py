"""Google Gemini provider. Messages are flattened to a single prompt for
maximum compatibility across SDK versions."""
from __future__ import annotations

from typing import Optional

from app.services.ai.base import LLMProvider, Message, flatten_messages


class GeminiProvider(LLMProvider):
    name = "gemini"

    def __init__(self, model: str, api_key: Optional[str]):
        super().__init__(model)
        self.api_key = api_key
        self._configured = False

    def is_available(self) -> bool:
        return bool(self.api_key)

    def _ensure_configured(self):
        if not self._configured:
            import google.generativeai as genai

            genai.configure(api_key=self.api_key)
            self._configured = True

    def chat(
        self, messages: list[Message], temperature: float = 0.4, max_tokens: int = 1024
    ) -> str:
        import google.generativeai as genai

        self._ensure_configured()
        prompt = flatten_messages(messages)
        model = genai.GenerativeModel(self.model)
        resp = model.generate_content(
            prompt,
            generation_config={
                "temperature": temperature,
                "max_output_tokens": max_tokens,
            },
        )
        return (getattr(resp, "text", "") or "").strip()
