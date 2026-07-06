"""Pydantic models shared across the API and services.

These models define the request/response contract for the HTTP API and the
internal data structures used by the RAG pipeline.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------
class DocumentStatus(str, Enum):
    """Lifecycle status of an uploaded document."""

    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"


class DocumentMetadata(BaseModel):
    """Metadata describing an uploaded and processed document."""

    id: str = Field(..., description="Unique document identifier.")
    filename: str = Field(..., description="Original file name.")
    file_type: str = Field(..., description="File extension, e.g. 'pdf'.")
    size_bytes: int = Field(..., description="File size in bytes.")
    chunk_count: int = Field(default=0, description="Number of chunks indexed.")
    status: DocumentStatus = Field(default=DocumentStatus.PROCESSING)
    error: Optional[str] = Field(default=None, description="Error message if failed.")
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)


class DocumentUploadResponse(BaseModel):
    """Response returned after uploading one or more documents."""

    documents: list[DocumentMetadata]
    message: str


# ---------------------------------------------------------------------------
# Chat / RAG
# ---------------------------------------------------------------------------
class Citation(BaseModel):
    """A single source citation backing part of an answer."""

    document_id: str
    filename: str
    chunk_id: str
    page: Optional[int] = None
    snippet: str = Field(..., description="Excerpt of the source chunk.")
    score: float = Field(..., description="Similarity score (higher = closer).")


class ChatRequest(BaseModel):
    """Incoming chat query."""

    session_id: str = Field(..., min_length=1, description="Client session id.")
    question: str = Field(..., min_length=1, description="User question.")


class ChatResponse(BaseModel):
    """Answer plus the sources used to ground it."""

    answer: str
    citations: list[Citation] = Field(default_factory=list)
    session_id: str


class ChatMessage(BaseModel):
    """A stored message in a conversation."""

    role: str = Field(..., description="'user' or 'assistant'.")
    content: str
    citations: list[Citation] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
class RetrievalSettings(BaseModel):
    """User-configurable retrieval and model settings."""

    chunk_size: int = Field(..., ge=100, le=4000)
    chunk_overlap: int = Field(..., ge=0, le=1000)
    top_k: int = Field(..., ge=1, le=20)
    embedding_model: str
    llm_provider: str
    llm_model: str


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------
class HealthResponse(BaseModel):
    """Basic health / readiness payload."""

    status: str
    app_name: str
    environment: str
    document_count: int
    llm_provider: str
    embedding_model: str
