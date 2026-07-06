"""Runtime settings endpoints.

Exposes the user-configurable retrieval and model settings. Updates mutate the
in-process settings singleton so changes take effect without a restart. Note
that changing the embedding model requires re-indexing existing documents to
take full effect.
"""

from __future__ import annotations

from fastapi import APIRouter

from backend.config import get_settings
from backend.models import RetrievalSettings
from backend.services.llm.factory import get_llm_provider
from backend.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/settings", tags=["settings"])


def _current() -> RetrievalSettings:
    settings = get_settings()
    return RetrievalSettings(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        top_k=settings.top_k,
        embedding_model=settings.embedding_model,
        llm_provider=settings.llm_provider,
        llm_model=settings.llm_model,
    )


@router.get("", response_model=RetrievalSettings)
def read_settings() -> RetrievalSettings:
    """Return the current retrieval and model settings."""
    return _current()


@router.put("", response_model=RetrievalSettings)
def update_settings(payload: RetrievalSettings) -> RetrievalSettings:
    """Update runtime settings. Applies immediately to new operations."""
    settings = get_settings()

    llm_changed = (
        settings.llm_provider != payload.llm_provider
        or settings.llm_model != payload.llm_model
    )

    settings.chunk_size = payload.chunk_size
    settings.chunk_overlap = payload.chunk_overlap
    settings.top_k = payload.top_k
    settings.embedding_model = payload.embedding_model
    settings.llm_provider = payload.llm_provider
    settings.llm_model = payload.llm_model

    # Rebuild the cached LLM provider if the provider/model changed.
    if llm_changed:
        get_llm_provider.cache_clear()
        logger.info("LLM provider settings changed; provider cache cleared")

    logger.info("Settings updated: %s", payload.model_dump())
    return _current()
