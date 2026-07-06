"""Text chunking.

Splits cleaned documents into overlapping chunks using LangChain's
``RecursiveCharacterTextSplitter``. Overlap preserves context across chunk
boundaries, which improves retrieval quality.
"""

from __future__ import annotations

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.utils.logger import get_logger

logger = get_logger(__name__)


def chunk_documents(
    documents: list[Document],
    chunk_size: int,
    chunk_overlap: int,
) -> list[Document]:
    """Split documents into overlapping chunks.

    Args:
        documents: Source documents (already cleaned).
        chunk_size: Target maximum characters per chunk.
        chunk_overlap: Characters shared between adjacent chunks.

    Returns:
        A flat list of chunk documents, each carrying the parent metadata.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    chunks = splitter.split_documents(documents)
    logger.info("Split %d document(s) into %d chunk(s)", len(documents), len(chunks))
    return chunks
