"""Chat service.

Implements the Retrieval-Augmented Generation flow:

1. Embed the question and retrieve the top-K most similar chunks.
2. Build a grounded prompt from the retrieved context.
3. Ask the configured LLM for an answer.
4. Return the answer together with source citations.

Conversation history is kept in memory per session id.
"""

from __future__ import annotations

import threading
from collections import defaultdict

from backend.config import get_settings
from backend.models import ChatMessage, ChatResponse, Citation
from backend.retriever import VectorStore
from backend.services.llm import get_llm_provider
from backend.services.prompts import (
    SYSTEM_PROMPT,
    build_context_block,
    build_user_prompt,
)
from backend.utils.logger import get_logger

logger = get_logger(__name__)

_SNIPPET_MAX_CHARS = 320


class ChatService:
    """Handles RAG queries and per-session conversation history."""

    def __init__(self) -> None:
        self._history: dict[str, list[ChatMessage]] = defaultdict(list)
        self._lock = threading.Lock()

    def _build_citations(self, results) -> tuple[list[Citation], list[str]]:
        """Convert retrieval results into citations and context snippets."""
        citations: list[Citation] = []
        snippets: list[str] = []

        for document, score in results:
            content = document.page_content.strip()
            snippets.append(content)
            snippet_preview = content[:_SNIPPET_MAX_CHARS]
            if len(content) > _SNIPPET_MAX_CHARS:
                snippet_preview += "..."

            citations.append(
                Citation(
                    document_id=document.metadata.get("document_id", "unknown"),
                    filename=document.metadata.get("filename", "unknown"),
                    chunk_id=document.metadata.get("chunk_id", "unknown"),
                    page=document.metadata.get("page"),
                    snippet=snippet_preview,
                    score=round(float(score), 4),
                )
            )
        return citations, snippets

    def ask(self, session_id: str, question: str) -> ChatResponse:
        """Answer a question using RAG and record it in session history."""
        settings = get_settings()

        results = VectorStore.instance().search(question, top_k=settings.top_k)

        if not results:
            answer = (
                "No documents have been indexed yet, or nothing relevant was "
                "found. Please upload documents on the Documents page first."
            )
            self._record(session_id, question, answer, [])
            return ChatResponse(answer=answer, citations=[], session_id=session_id)

        citations, snippets = self._build_citations(results)

        context_block = build_context_block(snippets)
        user_prompt = build_user_prompt(question, context_block)

        provider = get_llm_provider()
        answer = provider.generate(SYSTEM_PROMPT, user_prompt)

        self._record(session_id, question, answer, citations)
        return ChatResponse(answer=answer, citations=citations, session_id=session_id)

    def _record(
        self,
        session_id: str,
        question: str,
        answer: str,
        citations: list[Citation],
    ) -> None:
        with self._lock:
            self._history[session_id].append(
                ChatMessage(role="user", content=question)
            )
            self._history[session_id].append(
                ChatMessage(role="assistant", content=answer, citations=citations)
            )

    def get_history(self, session_id: str) -> list[ChatMessage]:
        """Return the conversation history for a session."""
        return list(self._history.get(session_id, []))

    def clear_history(self, session_id: str) -> None:
        """Clear the conversation history for a session."""
        with self._lock:
            self._history.pop(session_id, None)


_service: ChatService | None = None


def get_chat_service() -> ChatService:
    """Return the shared chat service singleton."""
    global _service
    if _service is None:
        _service = ChatService()
    return _service
