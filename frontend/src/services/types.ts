/** Shared API types mirroring the backend Pydantic models. */

export type DocumentStatus = "processing" | "indexed" | "failed";

export interface DocumentMetadata {
  id: string;
  filename: string;
  file_type: string;
  size_bytes: number;
  chunk_count: number;
  status: DocumentStatus;
  error?: string | null;
  uploaded_at: string;
}

export interface Citation {
  document_id: string;
  filename: string;
  chunk_id: string;
  page?: number | null;
  snippet: string;
  score: number;
}

export interface ChatResponse {
  answer: string;
  citations: Citation[];
  session_id: string;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  citations: Citation[];
  timestamp: string;
}

export interface RetrievalSettings {
  chunk_size: number;
  chunk_overlap: number;
  top_k: number;
  embedding_model: string;
  llm_provider: string;
  llm_model: string;
}

export interface HealthResponse {
  status: string;
  app_name: string;
  environment: string;
  document_count: number;
  llm_provider: string;
  embedding_model: string;
}
