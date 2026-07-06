"""Document loading.

Parses supported file formats (PDF, DOCX, TXT, Markdown) into LangChain
``Document`` objects, preserving useful metadata such as the page number.
Each loader is a small, focused function so the set of supported formats can be
extended easily.
"""

from __future__ import annotations

from pathlib import Path

from langchain_core.documents import Document

from backend.utils.logger import get_logger

logger = get_logger(__name__)

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".markdown"}


class UnsupportedFileTypeError(ValueError):
    """Raised when a file extension is not supported."""


def _load_pdf(path: Path) -> list[Document]:
    """Load a PDF, one ``Document`` per page (1-indexed page metadata)."""
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    documents: list[Document] = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            documents.append(
                Document(page_content=text, metadata={"page": page_number})
            )
    return documents


def _load_docx(path: Path) -> list[Document]:
    """Load a DOCX file into a single ``Document``."""
    import docx

    document = docx.Document(str(path))
    text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    return [Document(page_content=text, metadata={})]


def _load_text(path: Path) -> list[Document]:
    """Load a plain-text or Markdown file into a single ``Document``."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    return [Document(page_content=text, metadata={})]


_LOADERS = {
    ".pdf": _load_pdf,
    ".docx": _load_docx,
    ".txt": _load_text,
    ".md": _load_text,
    ".markdown": _load_text,
}


def load_document(path: Path) -> list[Document]:
    """Load a file into a list of LangChain ``Document`` objects.

    Args:
        path: Absolute path to the file on disk.

    Returns:
        A list of documents (one per page for PDFs, otherwise a single item).

    Raises:
        UnsupportedFileTypeError: If the extension is not supported.
    """
    extension = path.suffix.lower()
    if extension not in _LOADERS:
        raise UnsupportedFileTypeError(f"Unsupported file type: {extension}")

    logger.info("Loading document: %s", path.name)
    documents = _LOADERS[extension](path)
    logger.info("Loaded %d section(s) from %s", len(documents), path.name)
    return documents
