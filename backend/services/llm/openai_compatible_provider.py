"""OpenAI-compatible LLM provider.

Works with any server that exposes an OpenAI-compatible ``/v1/chat/completions``
endpoint, such as LM Studio, vLLM, or llama.cpp's server. No paid API is
required — the API key is typically a placeholder for local servers.
"""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from backend.config import get_settings
from backend.services.llm.base import LLMProvider
from backend.utils.logger import get_logger

logger = get_logger(__name__)


class OpenAICompatibleProvider(LLMProvider):
    """Chat completions backed by a local OpenAI-compatible endpoint."""

    def __init__(self) -> None:
        settings = get_settings()
        self._client = ChatOpenAI(
            base_url=settings.openai_base_url,
            api_key=settings.openai_api_key,
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens,
        )
        logger.info(
            "Initialized OpenAI-compatible provider (model=%s, url=%s)",
            settings.llm_model,
            settings.openai_base_url,
        )

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]
        response = self._client.invoke(messages)
        return str(response.content).strip()
