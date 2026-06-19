"""Provider factory — `AI_PROVIDER` env var decides which backend powers the app."""
from __future__ import annotations

from functools import lru_cache
from typing import Optional

from app.core.config import settings
from app.services.ai.base import LLMProvider
from app.services.ai.gemini_provider import GeminiProvider
from app.services.ai.groq_provider import GroqProvider
from app.services.ai.ollama_provider import OllamaProvider
from app.services.ai.openai_provider import OpenAIProvider


def _build(name: str) -> LLMProvider:
    name = (name or "groq").lower()
    if name == "ollama":
        return OllamaProvider(settings.ollama_model, settings.ollama_base_url)
    if name == "gemini":
        return GeminiProvider(settings.gemini_model, settings.gemini_api_key)
    if name == "openai":
        return OpenAIProvider(settings.openai_model, settings.openai_api_key)
    # default → groq
    return GroqProvider(settings.groq_model, settings.groq_api_key)


@lru_cache
def get_provider(name: Optional[str] = None) -> LLMProvider:
    """Return a cached provider instance. Pass a name to override the env default."""
    return _build(name or settings.ai_provider)
