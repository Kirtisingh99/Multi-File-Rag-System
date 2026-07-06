import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "@/services/api";
import type { ChatMessage } from "@/services/types";

/** A stable per-browser session id, persisted in localStorage. */
function getSessionId(): string {
  const key = "rag-session-id";
  let id = localStorage.getItem(key);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(key, id);
  }
  return id;
}

/** Manages a single chat session: history, sending questions, clearing. */
export function useChat() {
  const sessionId = useRef(getSessionId());
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getHistory(sessionId.current)
      .then(setMessages)
      .catch(() => setMessages([]));
  }, []);

  const send = useCallback(async (question: string) => {
    const trimmed = question.trim();
    if (!trimmed) return;

    setError(null);
    setSending(true);

    // Optimistically append the user's message.
    setMessages((prev) => [
      ...prev,
      { role: "user", content: trimmed, citations: [], timestamp: new Date().toISOString() },
    ]);

    try {
      const response = await api.ask(sessionId.current, trimmed);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: response.answer,
          citations: response.citations,
          timestamp: new Date().toISOString(),
        },
      ]);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to get an answer");
    } finally {
      setSending(false);
    }
  }, []);

  const clear = useCallback(async () => {
    await api.clearHistory(sessionId.current);
    setMessages([]);
    setError(null);
  }, []);

  return { messages, sending, error, send, clear };
}
