"""Document service.

Owns the lifecycle of uploaded documents: saving files to disk, running the
ingestion pipeline, indexing chunks in the vector store, and maintaining a
lightweight metadata registry persisted as JSON.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from backend.config import get_settings
from backend.models import DocumentMetadata, DocumentStatus
from backend.rag import process_document
from backend.rag.document_loader import SUPPORTED_EXTENSIONS
from backend.retriever import VectorStore
from backend.utils.logger import get_logger

logger = get_logger(__name__)

_REGISTRY_FILE = "documents.json"
_lock = threading.Lock()


class DocumentService:
    """Manages document storage, indexing, and metadata."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._registry_path: Path = self._settings.data_dir / _REGISTRY_FILE
        self._registry: dict[str, DocumentMetadata] = {}
        self._load_registry()

    # -- registry persistence --------------------------------------------
    def _load_registry(self) -> None:
        if self._registry_path.exists():
            try:
                raw = json.loads(self._registry_path.read_text(encoding="utf-8"))
                self._registry = {
                    doc_id: DocumentMetadata(**data) for doc_id, data in raw.items()
                }
                logger.info("Loaded %d document(s) from registry", len(self._registry))
            except Exception:  # noqa: BLE001
                logger.exception("Failed to load document registry; starting empty")
                self._registry = {}

    def _save_registry(self) -> None:
        payload = {
            doc_id: json.loads(meta.model_dump_json())
            for doc_id, meta in self._registry.items()
        }
        self._registry_path.write_text(
            json.dumps(payload, indent=2), encoding="utf-8"
        )

    # -- queries ----------------------------------------------------------
    def list_documents(self) -> list[DocumentMetadata]:
        """Return all documents, newest first."""
        return sorted(
            self._registry.values(), key=lambda d: d.uploaded_at, reverse=True
        )

    def count(self) -> int:
        """Number of registered documents."""
        return len(self._registry)

    # -- ingestion --------------------------------------------------------
    async def upload(self, file: UploadFile) -> DocumentMetadata:
        """Persist an uploaded file, index it, and record metadata."""
        filename = file.filename or "untitled"
        extension = Path(filename).suffix.lower()
        if extension not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {extension or 'unknown'}")

        document_id = uuid4().hex
        stored_path = self._settings.upload_dir / f"{document_id}{extension}"

        content = await file.read()
        stored_path.write_bytes(content)

        metadata = DocumentMetadata(
            id=document_id,
            filename=filename,
            file_type=extension.lstrip("."),
            size_bytes=len(content),
            status=DocumentStatus.PROCESSING,
        )

        with _lock:
            self._registry[document_id] = metadata
            self._save_registry()

        self._index_document(document_id, stored_path, filename)
        return self._registry[document_id]

    def _index_document(self, document_id: str, path: Path, filename: str) -> None:
        """Run ingestion + indexing for a stored file and update its status."""
        try:
            chunks = process_document(
                path=path,
                document_id=document_id,
                filename=filename,
                chunk_size=self._settings.chunk_size,
                chunk_overlap=self._settings.chunk_overlap,
            )
            count = VectorStore.instance().add_documents(chunks)

            with _lock:
                meta = self._registry[document_id]
                meta.chunk_count = count
                meta.status = DocumentStatus.INDEXED
                meta.error = None
                self._save_registry()
        except Exception as exc:  # noqa: BLE001
            logger.exception("Failed to index document %s", filename)
            with _lock:
                meta = self._registry[document_id]
                meta.status = DocumentStatus.FAILED
                meta.error = str(exc)
                self._save_registry()

    def reindex(self, document_id: str) -> DocumentMetadata:
        """Re-run ingestion for an existing document."""
        meta = self._get_or_raise(document_id)
        stored_path = self._settings.upload_dir / f"{document_id}.{meta.file_type}"
        if not stored_path.exists():
            raise FileNotFoundError("Stored file is missing; cannot reindex.")

        # Drop old vectors first to avoid duplicates.
        VectorStore.instance().delete_document(document_id)

        with _lock:
            meta.status = DocumentStatus.PROCESSING
            meta.chunk_count = 0
            self._save_registry()

        self._index_document(document_id, stored_path, meta.filename)
        return self._registry[document_id]

    # -- deletion ---------------------------------------------------------
    def delete(self, document_id: str) -> None:
        """Delete a document's file, vectors, and metadata."""
        meta = self._get_or_raise(document_id)

        VectorStore.instance().delete_document(document_id)

        stored_path = self._settings.upload_dir / f"{document_id}.{meta.file_type}"
        stored_path.unlink(missing_ok=True)

        with _lock:
            self._registry.pop(document_id, None)
            self._save_registry()
        logger.info("Deleted document %s", meta.filename)

    def get_filename(self, document_id: str) -> str:
        """Return the original filename for a document id (or the id)."""
        meta = self._registry.get(document_id)
        return meta.filename if meta else document_id

    def _get_or_raise(self, document_id: str) -> DocumentMetadata:
        meta = self._registry.get(document_id)
        if meta is None:
            raise KeyError(f"Document not found: {document_id}")
        return meta


_service: DocumentService | None = None


def get_document_service() -> DocumentService:
    """Return the shared document service singleton."""
    global _service
    if _service is None:
        _service = DocumentService()
    return _service
