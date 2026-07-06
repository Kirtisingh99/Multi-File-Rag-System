"""Health and readiness endpoints."""

from __future__ import annotations

from fastapi import APIRouter

from backend.config import get_settings
from backend.models import HealthResponse
from backend.services import get_document_service

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Return basic service health and configuration info."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        environment=settings.environment,
        document_count=get_document_service().count(),
        llm_provider=settings.llm_provider,
        embedding_model=settings.embedding_model,
    )
