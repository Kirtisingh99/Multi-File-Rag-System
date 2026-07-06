/**
 * Thin API client for the RAG backend.
 *
 * All requests go through a single `request` helper that handles JSON parsing
 * and error normalization. The base URL is configurable via `VITE_API_BASE_URL`
 * and defaults to a relative path (handled by the Vite dev proxy).
 */

import type {
  ChatMessage,
  ChatResponse,
  DocumentMetadata,
  HealthResponse,
  RetrievalSettings,
} from "./types";

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "";
const API = `${BASE_URL}/api/v1`;

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API}${path}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      detail = body.detail ?? detail;
    } catch {
      /* keep default message */
    }
    throw new Error(detail);
  }

  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const api = {
  // --- Health ---
  health: () => request<HealthResponse>("/health"),

  // --- Documents ---
  listDocuments: () => request<DocumentMetadata[]>("/documents"),

  uploadDocuments: async (files: File[]) => {
    const form = new FormData();
    files.forEach((file) => form.append("files", file));
    const response = await fetch(`${API}/documents`, {
      method: "POST",
      body: form,
    });
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(body.detail ?? "Upload failed");
    }
    return response.json() as Promise<{
      documents: DocumentMetadata[];
      message: string;
    }>;
  },

  reindexDocument: (id: string) =>
    request<DocumentMetadata>(`/documents/${id}/reindex`, { method: "POST" }),

  deleteDocument: (id: string) =>
    request<void>(`/documents/${id}`, { method: "DELETE" }),

  // --- Chat ---
  ask: (sessionId: string, question: string) =>
    request<ChatResponse>("/chat", {
      method: "POST",
      body: JSON.stringify({ session_id: sessionId, question }),
    }),

  getHistory: (sessionId: string) =>
    request<ChatMessage[]>(`/chat/${sessionId}/history`),

  clearHistory: (sessionId: string) =>
    request<void>(`/chat/${sessionId}/history`, { method: "DELETE" }),

  // --- Settings ---
  getSettings: () => request<RetrievalSettings>("/settings"),

  updateSettings: (settings: RetrievalSettings) =>
    request<RetrievalSettings>("/settings", {
      method: "PUT",
      body: JSON.stringify(settings),
    }),
};
