"""Ollama LLM provider.

Talks to a locally-running Ollama server via the LangChain ``ChatOllama``
integration. Requires Ollama to be installed and a model pulled, e.g.::

    ollama pull llama3.2
"""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

from backend.config import get_settings
from backend.services.llm.base import LLMProvider
from backend.utils.logger import get_logger

logger = get_logger(__name__)


class OllamaProvider(LLMProvider):
    """Chat completions backed by a local Ollama server."""

    def __init__(self) -> None:
        settings = get_settings()
        self._client = ChatOllama(
            base_url=settings.ollama_base_url,
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            num_predict=settings.llm_max_tokens,
        )
        logger.info(
            "Initialized Ollama provider (model=%s, url=%s)",
            settings.llm_model,
            settings.ollama_base_url,
        )

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]
        response = self._client.invoke(messages)
        return str(response.content).strip()
