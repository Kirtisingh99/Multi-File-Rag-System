"""Document management endpoints: upload, list, delete, reindex."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, UploadFile, status

from backend.models import DocumentMetadata, DocumentUploadResponse
from backend.services import get_document_service
from backend.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("", response_model=list[DocumentMetadata])
def list_documents() -> list[DocumentMetadata]:
    """List all uploaded documents with their metadata."""
    return get_document_service().list_documents()


@router.post("", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_documents(files: list[UploadFile]) -> DocumentUploadResponse:
    """Upload one or more documents and index them for retrieval."""
    if not files:
        raise HTTPException(status_code=400, detail="No files provided.")

    service = get_document_service()
    processed: list[DocumentMetadata] = []
    errors: list[str] = []

    for file in files:
        try:
            processed.append(await service.upload(file))
        except ValueError as exc:
            errors.append(f"{file.filename}: {exc}")

    if not processed and errors:
        raise HTTPException(status_code=400, detail="; ".join(errors))

    message = f"Processed {len(processed)} file(s)."
    if errors:
        message += f" Skipped: {'; '.join(errors)}"

    return DocumentUploadResponse(documents=processed, message=message)


@router.post("/{document_id}/reindex", response_model=DocumentMetadata)
def reindex_document(document_id: str) -> DocumentMetadata:
    """Re-run ingestion and indexing for an existing document."""
    service = get_document_service()
    try:
        return service.reindex(document_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Document not found.")
    except FileNotFoundError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: str) -> None:
    """Delete a document, its file, and its vectors."""
    service = get_document_service()
    try:
        service.delete(document_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Document not found.")
