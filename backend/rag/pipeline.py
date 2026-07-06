"""Ingestion pipeline.

Orchestrates the document processing workflow as a sequence of independent,
reusable stages::

    load -> clean -> chunk -> (embed + store handled by the vector store)

The pipeline returns fully-prepared chunk ``Document`` objects with the
metadata needed for retrieval and citations.
"""

from __future__ import annotations

from pathlib import Path

from langchain_core.documents import Document

from backend.rag.chunker import chunk_documents
from backend.rag.document_loader import load_document
from backend.rag.text_cleaner import clean_text
from backend.utils.logger import get_logger

logger = get_logger(__name__)


def process_document(
    path: Path,
    document_id: str,
    filename: str,
    chunk_size: int,
    chunk_overlap: int,
) -> list[Document]:
    """Run a file through the full ingestion pipeline.

    Args:
        path: Path to the file on disk.
        document_id: Stable identifier for the source document.
        filename: Original file name (used for citations).
        chunk_size: Target characters per chunk.
        chunk_overlap: Overlap characters between chunks.

    Returns:
        A list of chunk documents ready to be embedded and indexed. Each chunk
        carries ``document_id``, ``filename``, ``chunk_id`` and (optionally)
        ``page`` metadata.
    """
    raw_documents = load_document(path)

    cleaned: list[Document] = []
    for doc in raw_documents:
        text = clean_text(doc.page_content)
        if text:
            cleaned.append(Document(page_content=text, metadata=dict(doc.metadata)))

    chunks = chunk_documents(cleaned, chunk_size, chunk_overlap)

    # Attach citation metadata to every chunk.
    for index, chunk in enumerate(chunks):
        chunk.metadata["document_id"] = document_id
        chunk.metadata["filename"] = filename
        chunk.metadata["chunk_id"] = f"{document_id}:{index}"

    logger.info("Prepared %d chunk(s) for document %s", len(chunks), filename)
    return chunks
