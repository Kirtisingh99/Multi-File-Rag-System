"""Chat / RAG endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from backend.models import ChatMessage, ChatRequest, ChatResponse
from backend.services import get_chat_service
from backend.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def ask(request: ChatRequest) -> ChatResponse:
    """Answer a question using retrieval-augmented generation."""
    try:
        return get_chat_service().ask(request.session_id, request.question)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Chat request failed")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to generate an answer: {exc}",
        )


@router.get("/{session_id}/history", response_model=list[ChatMessage])
def get_history(session_id: str) -> list[ChatMessage]:
    """Return the conversation history for a session."""
    return get_chat_service().get_history(session_id)


@router.delete("/{session_id}/history", status_code=status.HTTP_204_NO_CONTENT)
def clear_history(session_id: str) -> None:
    """Clear the conversation history for a session."""
    get_chat_service().clear_history(session_id)
