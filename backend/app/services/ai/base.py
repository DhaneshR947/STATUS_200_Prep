"""LLMProvider abstract base class + shared helpers.

Every concrete provider (Ollama, Gemini, OpenAI, Groq) implements `chat()` and
`is_available()`. Everything else (completions, JSON-mode, message flattening)
is provided here so providers stay tiny.
"""
from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from typing import Any, Optional

Message = dict[str, str]


def flatten_messages(messages: list[Message]) -> str:
    """Render a chat transcript into a single prompt (for text-only models)."""
    parts: list[str] = []
    for m in messages:
        role = m.get("role", "user")
        content = m.get("content", "")
        if role == "system":
            parts.append(f"[System instructions]\n{content}")
        elif role == "assistant":
            parts.append(f"Assistant: {content}")
        else:
            parts.append(f"User: {content}")
    parts.append("Assistant:")
    return "\n\n".join(parts)


def extract_json(text: str) -> dict[str, Any]:
    """Best-effort extraction of a JSON object from an LLM response."""
    if not text:
        return {}
    text = text.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fenced:
        candidate = fenced.group(1)
    else:
        start, end = text.find("{"), text.rfind("}")
        candidate = text[start : end + 1] if (start != -1 and end > start) else text
    try:
        return json.loads(candidate)
    except Exception:
        # Try to repair trailing commas, then give up gracefully.
        try:
            return json.loads(re.sub(r",\s*([}\]])", r"\1", candidate))
        except Exception:
            return {}


class LLMProvider(ABC):
    """Uniform interface across every LLM backend."""

    name: str = "base"

    def __init__(self, model: str):
        self.model = model

    # --- the only thing providers must implement -------------------------
    @abstractmethod
    def chat(
        self, messages: list[Message], temperature: float = 0.4, max_tokens: int = 1024
    ) -> str:
        ...

    @abstractmethod
    def is_available(self) -> bool:
        ...

    # --- shared conveniences --------------------------------------------
    def complete(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.4,
        max_tokens: int = 1024,
    ) -> str:
        messages: list[Message] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return self.chat(messages, temperature=temperature, max_tokens=max_tokens)

    def json_complete(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 1024,
    ) -> dict[str, Any]:
        instruction = (
            "\n\nRespond with ONLY a single valid JSON object. "
            "No prose, no markdown, no code fences."
        )
        raw = self.complete(
            prompt + instruction,
            system=system,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return extract_json(raw)
