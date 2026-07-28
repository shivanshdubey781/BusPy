"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — Configuration

Description:
Reads AI provider credentials and feature flags from
environment variables only.  Deliberately isolated from
backend/app/config/settings.py so that a misconfigured
value here can never affect the existing settings layer.

Version:
0.7.0-beta add-on
-------------------------------------------------------
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AIProviderConfig:
    """Immutable snapshot of AI provider configuration.

    Attributes
    ----------
    provider:
        Active provider name: "groq", "gemini", or "none" (fallback).
    api_key:
        API key for the active provider.  Empty string when no key
        is available — the advisor must then use the fallback path.
    model:
        Model identifier to request from the provider.
    timeout_sec:
        HTTP request timeout in seconds.
    max_retries:
        Maximum number of retry attempts before giving up and falling
        back to the deterministic rule-based path.
    enabled:
        Whether the Site Recommendation feature is switched on.
        When False, the engine returns a fallback result immediately.
    """

    provider: str
    api_key: str
    model: str
    timeout_sec: float
    max_retries: int
    enabled: bool


# ---------------------------------------------------------------------------
# Provider model defaults
# ---------------------------------------------------------------------------

_GROQ_DEFAULT_MODEL = "llama3-70b-8192"
_GEMINI_DEFAULT_MODEL = "gemini-1.5-flash"


def get_ai_provider_config() -> AIProviderConfig:
    """Read AI provider settings from environment variables.

    Environment variables read (all optional):
        GROQ_API_KEY              — Groq API key
        GEMINI_API_KEY            — Google Gemini API key
        SITE_RECOMMENDATION_ENABLED — "true"/"false" (default: "true")
        SITE_AI_TIMEOUT_SEC       — float, default 15.0
        SITE_AI_MAX_RETRIES       — int, default 2
        SITE_AI_MODEL             — override default model name

    Selection logic:
        1. If GROQ_API_KEY is set → provider = "groq"
        2. Elif GEMINI_API_KEY is set → provider = "gemini"
        3. Else → provider = "none" (deterministic fallback will be used)

    Returns
    -------
    AIProviderConfig
        Always returns a valid config object; never raises.
    """

    enabled_raw = os.environ.get("SITE_RECOMMENDATION_ENABLED", "true").strip().lower()
    enabled = enabled_raw not in ("false", "0", "no", "off")

    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    try:
        timeout_sec = float(os.environ.get("SITE_AI_TIMEOUT_SEC", "15.0"))
    except (ValueError, TypeError):
        timeout_sec = 15.0

    try:
        max_retries = int(os.environ.get("SITE_AI_MAX_RETRIES", "2"))
    except (ValueError, TypeError):
        max_retries = 2

    model_override = os.environ.get("SITE_AI_MODEL", "").strip()

    if groq_key:
        provider = "groq"
        api_key = groq_key
        default_model = _GROQ_DEFAULT_MODEL
    elif gemini_key:
        provider = "gemini"
        api_key = gemini_key
        default_model = _GEMINI_DEFAULT_MODEL
    else:
        provider = "none"
        api_key = ""
        default_model = ""

    model = model_override or default_model

    return AIProviderConfig(
        provider=provider,
        api_key=api_key,
        model=model,
        timeout_sec=timeout_sec,
        max_retries=max_retries,
        enabled=enabled,
    )
