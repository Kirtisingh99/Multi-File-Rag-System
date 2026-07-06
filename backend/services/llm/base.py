"""LLM provider interface.

Defines the abstract contract every provider must implement. Application logic
depends only on this interface, so providers (Ollama, OpenAI-compatible, ...)
can be swapped purely through configuration.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """Abstract base class for chat-completion LLM providers."""

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Generate a completion.

        Args:
            system_prompt: Instructions that shape the assistant's behavior.
            user_prompt: The user-facing prompt (question + retrieved context).

        Returns:
            The generated text answer.
        """
        raise NotImplementedError
