"""LLM provider factory.

Selects and caches the configured provider. Adding a new provider only requires
implementing ``LLMProvider`` and registering it here.
"""

from __future__ import annotations

from functools import lru_cache

from backend.config import get_settings
from backend.services.llm.base import LLMProvider
from backend.services.llm.ollama_provider import OllamaProvider
from backend.services.llm.openai_compatible_provider import OpenAICompatibleProvider
from backend.utils.logger import get_logger

logger = get_logger(__name__)

_PROVIDERS = {
    "ollama": OllamaProvider,
    "openai_compatible": OpenAICompatibleProvider,
}


@lru_cache
def get_llm_provider() -> LLMProvider:
    """Return the configured LLM provider (cached)."""
    settings = get_settings()
    provider_key = settings.llm_provider.lower()

    provider_cls = _PROVIDERS.get(provider_key)
    if provider_cls is None:
        supported = ", ".join(_PROVIDERS)
        raise ValueError(
            f"Unknown LLM provider '{provider_key}'. Supported: {supported}"
        )

    logger.info("Using LLM provider: %s", provider_key)
    return provider_cls()
