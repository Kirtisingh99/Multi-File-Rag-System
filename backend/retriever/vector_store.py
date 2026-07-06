"""FAISS vector store.

A thin persistence + search layer over LangChain's FAISS integration. It
handles:

* creating / loading a FAISS index from disk,
* adding chunk embeddings for a document,
* deleting all chunks belonging to a document,
* similarity search returning cosine-similarity scores.

Embeddings are normalized, so we use the inner-product distance strategy which
yields cosine similarity where a *higher* score means a closer match.
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Optional
from uuid import uuid4

from langchain_community.vectorstores import FAISS
from langchain_community.vectorstores.utils import DistanceStrategy
from langchain_core.documents import Document

from backend.config import get_settings
from backend.embeddings import get_embeddings
from backend.utils.logger import get_logger

logger = get_logger(__name__)

_INDEX_NAME = "faiss_index"


class VectorStore:
    """Process-wide singleton wrapper around a persisted FAISS index."""

    _instance: Optional["VectorStore"] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        settings = get_settings()
        self._index_dir: Path = settings.index_dir
        self._embeddings = get_embeddings(settings.embedding_model)
        self._store: Optional[FAISS] = None
        self._load()

    # -- singleton access -------------------------------------------------
    @classmethod
    def instance(cls) -> "VectorStore":
        """Return the shared vector store instance (thread-safe)."""
        with cls._lock:
            if cls._instance is None:
                cls._instance = VectorStore()
            return cls._instance

    # -- persistence ------------------------------------------------------
    def _index_path(self) -> Path:
        return self._index_dir / f"{_INDEX_NAME}.faiss"

    def _load(self) -> None:
        """Load an existing index from disk, if present."""
        if self._index_path().exists():
            try:
                self._store = FAISS.load_local(
                    folder_path=str(self._index_dir),
                    embeddings=self._embeddings,
                    index_name=_INDEX_NAME,
                    allow_dangerous_deserialization=True,
                )
                logger.info("Loaded FAISS index from %s", self._index_dir)
            except Exception:  # noqa: BLE001 - log and start fresh
                logger.exception("Failed to load FAISS index; starting empty")
                self._store = None
        else:
            logger.info("No existing FAISS index found; will create on first add")

    def _save(self) -> None:
        if self._store is not None:
            self._store.save_local(
                folder_path=str(self._index_dir), index_name=_INDEX_NAME
            )
            logger.info("Persisted FAISS index to %s", self._index_dir)

    # -- mutations --------------------------------------------------------
    def add_documents(self, chunks: list[Document]) -> int:
        """Embed and index chunk documents. Returns the number added."""
        if not chunks:
            return 0

        ids = [str(uuid4()) for _ in chunks]

        if self._store is None:
            self._store = FAISS.from_documents(
                documents=chunks,
                embedding=self._embeddings,
                ids=ids,
                distance_strategy=DistanceStrategy.MAX_INNER_PRODUCT,
            )
        else:
            self._store.add_documents(documents=chunks, ids=ids)

        self._save()
        logger.info("Indexed %d chunk(s)", len(chunks))
        return len(chunks)

    def delete_document(self, document_id: str) -> int:
        """Delete all chunks belonging to ``document_id``. Returns count removed."""
        if self._store is None:
            return 0

        # Find the internal vector ids whose metadata matches the document.
        matching_ids = [
            vector_id
            for vector_id, doc in self._store.docstore._dict.items()  # noqa: SLF001
            if doc.metadata.get("document_id") == document_id
        ]

        if not matching_ids:
            return 0

        self._store.delete(matching_ids)
        self._save()
        logger.info("Deleted %d chunk(s) for document %s", len(matching_ids), document_id)
        return len(matching_ids)

    # -- retrieval --------------------------------------------------------
    def search(self, query: str, top_k: int) -> list[tuple[Document, float]]:
        """Return the ``top_k`` most similar chunks with their scores."""
        if self._store is None:
            return []
        return self._store.similarity_search_with_score(query, k=top_k)

    # -- introspection ----------------------------------------------------
    def chunk_count(self) -> int:
        """Total number of indexed chunks."""
        if self._store is None:
            return 0
        return self._store.index.ntotal
