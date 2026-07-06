import { useEffect, useRef, useState } from "react";
import { SendHorizonal, Trash2, MessageSquare } from "lucide-react";
import { Layout } from "@/components/Layout";
import { ChatMessage } from "@/components/ChatMessage";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Spinner } from "@/components/ui/spinner";
import { useChat } from "@/hooks/useChat";

export function ChatPage() {
  const { messages, sending, error, send, clear } = useChat();
  const [input, setInput] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, sending]);

  const submit = async () => {
    if (!input.trim() || sending) return;
    const question = input;
    setInput("");
    await send(question);
  };

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      void submit();
    }
  };

  return (
    <Layout
      title="Chat"
      subtitle="Ask questions across all your uploaded documents"
      actions={
        messages.length > 0 && (
          <Button variant="outline" size="sm" onClick={() => void clear()}>
            <Trash2 className="h-4 w-4" />
            Clear
          </Button>
        )
      }
    >
      <div className="flex h-full flex-col">
        <div ref={scrollRef} className="flex-1 overflow-y-auto px-8 py-6">
          <div className="mx-auto flex max-w-3xl flex-col gap-6">
            {messages.length === 0 && !sending && (
              <div className="mt-24 flex flex-col items-center text-center text-muted-foreground">
                <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-primary/15">
                  <MessageSquare className="h-7 w-7 text-primary" />
                </div>
                <h2 className="text-lg font-semibold text-foreground">
                  Start a conversation
                </h2>
                <p className="mt-1 max-w-sm text-sm">
                  Upload documents on the Documents page, then ask anything. Answers
                  are grounded in your sources with citations.
                </p>
              </div>
            )}

            {messages.map((m, i) => (
              <ChatMessage key={i} message={m} />
            ))}

            {sending && (
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Spinner className="text-primary" />
                Thinking…
              </div>
            )}

            {error && (
              <div className="rounded-md border border-destructive/40 bg-destructive/10 px-4 py-2 text-sm text-red-400">
                {error}
              </div>
            )}
          </div>
        </div>

        <div className="border-t border-border px-8 py-4">
          <div className="mx-auto flex max-w-3xl items-end gap-2">
            <Textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={onKeyDown}
              placeholder="Ask a question about your documents…"
              rows={1}
              className="max-h-40"
            />
            <Button onClick={() => void submit()} disabled={sending || !input.trim()} size="icon" className="h-11 w-11">
              <SendHorizonal className="h-5 w-5" />
            </Button>
          </div>
        </div>
      </div>
    </Layout>
  );
}
