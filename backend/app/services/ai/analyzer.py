"""High-level AI capabilities built on top of any provider.

Public API:
  - analyze_incident(title, description) -> {category, severity, confidence,
                                             summary, recommended_actions}
  - chat_reply(messages)                 -> str
  - classify(text, labels)               -> str
  - summarize(text)                      -> str
  - assess_risk(text)                    -> {severity, confidence, rationale}
  - recommend_actions(text)              -> list[str]

All functions degrade gracefully to a deterministic heuristic if the configured
provider is missing/unreachable — so a live demo never hard-crashes.
"""
from __future__ import annotations

import logging
from typing import Any, Optional

from app.prompts.packs import PromptPack, get_pack
from app.services.ai.base import LLMProvider
from app.services.ai.factory import get_provider

logger = logging.getLogger("ai.analyzer")

# --------------------------------------------------------------------------
# Normalisation helpers
# --------------------------------------------------------------------------
_SEVERITY_SYNONYMS = {
    "info": "low", "informational": "low", "minor": "low", "trivial": "low",
    "moderate": "medium", "med": "medium", "normal": "medium",
    "major": "high", "serious": "high", "severe": "high", "urgent": "high",
    "emergency": "critical", "extreme": "critical", "fatal": "critical",
    "life-threatening": "critical",
}

_CRITICAL_WORDS = [
    "weapon", "gun", "knife", "kill", "suicide", "self-harm", "dying", "trapped",
    "fire", "bleeding", "overdose", "drowning", "emergency", "unconscious",
    "immediate danger", "right now", "being attacked", "can't breathe",
]
_HIGH_WORDS = [
    "threat", "violence", "assault", "abuse", "stalk", "injury", "hurt",
    "danger", "urgent", "stolen", "fraud", "scam", "flood", "crash",
    "collision", "harass", "weapon", "missing child",
]
_MEDIUM_WORDS = [
    "broken", "damage", "leak", "suspicious", "worried", "concern", "repeated",
    "ongoing", "missing", "complaint", "hazard", "pothole",
]


def _clamp_confidence(value: Any) -> float:
    try:
        f = float(value)
    except (TypeError, ValueError):
        return 0.6
    if f > 1.0:  # model returned a percentage
        f = f / 100.0 if f <= 100.0 else 1.0
    return round(max(0.0, min(1.0, f)), 2)


def _match_category(value: Any, categories: list[str]) -> str:
    other = next((c for c in categories if c.lower() == "other"), categories[-1])
    if not value:
        return other
    v = str(value).strip().lower()
    for c in categories:
        if c.lower() == v:
            return c
    for c in categories:
        if v and (v in c.lower() or c.lower() in v):
            return c
    return other


def _match_severity(value: Any, levels: list[str]) -> str:
    default = "medium" if "medium" in levels else levels[min(1, len(levels) - 1)]
    if not value:
        return default
    v = str(value).strip().lower()
    for level in levels:
        if level.lower() == v:
            return level
    mapped = _SEVERITY_SYNONYMS.get(v)
    if mapped and mapped in levels:
        return mapped
    return default


def _keyword_category(text: str, categories: list[str]) -> str:
    text = text.lower()
    best, best_score = None, 0
    for c in categories:
        if c.lower() == "other":
            continue
        words = [w for w in c.lower().replace("/", " ").split() if len(w) > 2]
        score = sum(1 for w in words if w in text)
        if score > best_score:
            best, best_score = c, score
    if best:
        return best
    return next((c for c in categories if c.lower() == "other"), categories[-1])


def _truncate(text: str, max_words: int = 60) -> str:
    words = (text or "").split()
    if len(words) <= max_words:
        return text.strip()
    return " ".join(words[:max_words]).strip() + "…"


def _fallback_summary(title: str, description: str) -> str:
    base = (description or "").strip() or (title or "").strip()
    return _truncate(base, 50) or "No further detail provided."


def _default_actions(pack: PromptPack, severity: str) -> list[str]:
    crisis = pack.crisis_note or "Contact the appropriate emergency service."
    table = {
        "critical": [
            "Escalate immediately to the relevant emergency responder.",
            crisis,
            "Notify a supervisor and open a priority case.",
        ],
        "high": [
            "Prioritise review within the next few hours.",
            "Assign to a responder and gather any missing details.",
            "Monitor closely for escalation.",
        ],
        "medium": [
            "Review within 24–48 hours.",
            "Acknowledge the report to the reporter.",
            "Log and watch for repeat or related reports.",
        ],
        "low": [
            "Add to the routine queue.",
            "Acknowledge receipt of the report.",
        ],
    }
    return table.get(severity, table["medium"])


def _coerce_actions(value: Any, pack: PromptPack, severity: str = "medium") -> list[str]:
    if isinstance(value, list):
        cleaned = [str(x).strip() for x in value if str(x).strip()]
        if cleaned:
            return cleaned[:6]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return _default_actions(pack, severity)


def _heuristic(title: str, description: str, pack: PromptPack) -> dict[str, Any]:
    text = f"{title} {description}".lower()
    if any(w in text for w in _CRITICAL_WORDS):
        severity, confidence = "critical", 0.55
    elif any(w in text for w in _HIGH_WORDS):
        severity, confidence = "high", 0.5
    elif any(w in text for w in _MEDIUM_WORDS):
        severity, confidence = "medium", 0.45
    else:
        severity, confidence = "low", 0.4
    severity = _match_severity(severity, pack.severity_levels)
    category = _keyword_category(text, pack.categories)
    return {
        "category": category,
        "severity": severity,
        "confidence": confidence,
        "summary": _fallback_summary(title, description),
        "recommended_actions": _default_actions(pack, severity),
        "provider": "heuristic",
        "model": "rule-based-fallback",
    }


# --------------------------------------------------------------------------
# Public capabilities
# --------------------------------------------------------------------------
def analyze_incident(
    title: str,
    description: str = "",
    *,
    pack: Optional[PromptPack] = None,
    provider: Optional[LLMProvider] = None,
) -> dict[str, Any]:
    """Universal incident analyzer — the contract from the spec.

    Output: {category, severity, confidence, summary, recommended_actions,
             provider, model}.
    """
    pack = pack or get_pack()
    provider = provider or get_provider()
    categories, levels = pack.categories, pack.severity_levels
    rules = "\n".join(f"  - {k}: {v}" for k, v in pack.severity_rules.items())

    prompt = (
        f'You are triaging a report for the "{pack.name}" platform.\n\n'
        f"REPORT\nTitle: {title}\n"
        f"Description: {description or '(no description provided)'}\n\n"
        f"TASK\n"
        f"1. Choose the single best category from: {categories}\n"
        f"2. Assign a severity from: {levels}\n"
        f"   Severity guidance:\n{rules}\n"
        f"3. Estimate confidence (0.0-1.0).\n"
        f"4. Write a concise 2-3 sentence professional summary.\n"
        f"5. List 3-5 concrete recommended actions for responders.\n\n"
        f'Return JSON exactly: {{"category": "...", "severity": "...", '
        f'"confidence": 0.0, "summary": "...", "recommended_actions": ["...", "..."]}}'
    )

    try:
        if not provider.is_available():
            raise RuntimeError(f"Provider '{provider.name}' is not configured")
        data = provider.json_complete(
            prompt, system=pack.system_prompt, temperature=0.15, max_tokens=700
        )
        if not data:
            raise ValueError("empty/invalid AI response")
        severity = _match_severity(data.get("severity"), levels)
        return {
            "category": _match_category(data.get("category"), categories),
            "severity": severity,
            "confidence": _clamp_confidence(data.get("confidence", 0.75)),
            "summary": (str(data.get("summary") or "").strip()
                        or _fallback_summary(title, description)),
            "recommended_actions": _coerce_actions(
                data.get("recommended_actions"), pack, severity
            ),
            "provider": provider.name,
            "model": provider.model,
        }
    except Exception as exc:  # noqa: BLE001 — demo resilience by design
        logger.warning("analyze_incident: AI failed (%s); using heuristic.", exc)
        return _heuristic(title, description, pack)


def chat_reply(
    messages: list[dict[str, str]],
    *,
    pack: Optional[PromptPack] = None,
    provider: Optional[LLMProvider] = None,
    system_extra: Optional[str] = None,
) -> str:
    """Conversational reply using the active pack's persona."""
    pack = pack or get_pack()
    provider = provider or get_provider()
    system = pack.system_prompt
    if pack.crisis_note:
        system += f"\n\nIMPORTANT: {pack.crisis_note}"
    if system_extra:
        system += f"\n\n{system_extra}"

    convo = [m for m in messages if m.get("role") in ("user", "assistant") and m.get("content")]
    full = [{"role": "system", "content": system}, *convo]
    try:
        if not provider.is_available():
            raise RuntimeError(f"Provider '{provider.name}' not configured")
        out = provider.chat(full, temperature=0.5, max_tokens=900)
        return out or _chat_fallback(pack)
    except Exception as exc:  # noqa: BLE001
        logger.warning("chat_reply: AI failed (%s).", exc)
        return _chat_fallback(pack)


def _chat_fallback(pack: PromptPack) -> str:
    note = f" {pack.crisis_note}" if pack.crisis_note else ""
    return (
        f"I'm having trouble reaching the AI service right now, but I'm still here "
        f"to help with {pack.name}. Please try again in a moment, and share as much "
        f"detail as you can.{note}"
    )


def classify(
    text: str,
    labels: Optional[list[str]] = None,
    *,
    pack: Optional[PromptPack] = None,
    provider: Optional[LLMProvider] = None,
) -> str:
    pack = pack or get_pack()
    labels = labels or pack.categories
    provider = provider or get_provider()
    prompt = (
        f"Classify the text into exactly ONE label.\nLabels: {labels}\n"
        f'Text: "{text}"\nReturn JSON: {{"label": "..."}}'
    )
    try:
        if not provider.is_available():
            raise RuntimeError("provider unavailable")
        data = provider.json_complete(prompt, temperature=0.0, max_tokens=40)
        return _match_category(data.get("label"), labels)
    except Exception:  # noqa: BLE001
        return _keyword_category(text, labels)


def summarize(
    text: str,
    *,
    max_words: int = 80,
    provider: Optional[LLMProvider] = None,
) -> str:
    provider = provider or get_provider()
    prompt = (
        f"Summarise the following in {max_words} words or fewer, in plain, neutral "
        f"language:\n\n{text}"
    )
    try:
        if not provider.is_available():
            raise RuntimeError("provider unavailable")
        out = provider.complete(prompt, temperature=0.2, max_tokens=300)
        return out.strip() or _truncate(text, max_words)
    except Exception:  # noqa: BLE001
        return _truncate(text, max_words)


def assess_risk(
    text: str,
    *,
    pack: Optional[PromptPack] = None,
    provider: Optional[LLMProvider] = None,
) -> dict[str, Any]:
    pack = pack or get_pack()
    provider = provider or get_provider()
    levels = pack.severity_levels
    rules = "\n".join(f"  - {k}: {v}" for k, v in pack.severity_rules.items())
    prompt = (
        f"Assess the risk severity of this situation.\nSeverity levels: {levels}\n"
        f"Guidance:\n{rules}\n\nSituation: {text}\n\n"
        f'Return JSON: {{"severity": "...", "confidence": 0.0, "rationale": "..."}}'
    )
    try:
        if not provider.is_available():
            raise RuntimeError("provider unavailable")
        data = provider.json_complete(
            prompt, system=pack.system_prompt, temperature=0.1, max_tokens=300
        )
        return {
            "severity": _match_severity(data.get("severity"), levels),
            "confidence": _clamp_confidence(data.get("confidence", 0.6)),
            "rationale": str(data.get("rationale") or "").strip(),
        }
    except Exception:  # noqa: BLE001
        h = _heuristic("", text, pack)
        return {
            "severity": h["severity"],
            "confidence": h["confidence"],
            "rationale": "Heuristic keyword-based assessment (AI unavailable).",
        }


def recommend_actions(
    text: str,
    *,
    severity: str = "medium",
    pack: Optional[PromptPack] = None,
    provider: Optional[LLMProvider] = None,
) -> list[str]:
    pack = pack or get_pack()
    provider = provider or get_provider()
    prompt = (
        f'For the "{pack.name}" platform, list 3-5 concrete, prioritised recommended '
        f"actions for responders given this situation:\n{text}\n\n"
        f'Return JSON: {{"recommended_actions": ["...", "..."]}}'
    )
    try:
        if not provider.is_available():
            raise RuntimeError("provider unavailable")
        data = provider.json_complete(
            prompt, system=pack.system_prompt, temperature=0.3, max_tokens=400
        )
        return _coerce_actions(data.get("recommended_actions"), pack, severity)
    except Exception:  # noqa: BLE001
        return _default_actions(pack, severity)
