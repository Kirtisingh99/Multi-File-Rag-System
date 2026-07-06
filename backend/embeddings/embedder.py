"""Embedding model wrapper.

Wraps a Hugging Face Sentence-Transformers model behind a tiny interface used
by the vector store. The model is loaded lazily and cached so it is only
initialized once per process.
"""

from __future__ import annotations

from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings

from backend.config import get_settings
from backend.utils.logger import get_logger

logger = get_logger(__name__)


@lru_cache
def get_embeddings(model_name: str | None = None) -> HuggingFaceEmbeddings:
    """Return a cached embeddings instance for the given model.

    Args:
        model_name: Optional override. Defaults to the configured model.

    Returns:
        A LangChain-compatible embeddings object.
    """
    settings = get_settings()
    name = model_name or settings.embedding_model

    logger.info("Loading embedding model: %s (%s)", name, settings.embedding_device)
    return HuggingFaceEmbeddings(
        model_name=name,
        model_kwargs={"device": settings.embedding_device},
        encode_kwargs={"normalize_embeddings": True},
    )
