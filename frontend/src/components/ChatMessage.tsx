import { Bot, User } from "lucide-react";
import type { ChatMessage as ChatMessageType } from "@/services/types";
import { SourceCitations } from "./SourceCitations";
import { cn } from "@/lib/utils";

/** Renders a single chat message bubble with optional citations. */
export function ChatMessage({ message }: { message: ChatMessageType }) {
  const isUser = message.role === "user";

  return (
    <div
      className={cn(
        "flex animate-fade-in gap-3",
        isUser ? "flex-row-reverse" : "flex-row"
      )}
    >
      <div
        className={cn(
          "flex h-8 w-8 shrink-0 items-center justify-center rounded-full",
          isUser ? "bg-secondary" : "bg-primary/15"
        )}
      >
        {isUser ? (
          <User className="h-4 w-4 text-secondary-foreground" />
        ) : (
          <Bot className="h-4 w-4 text-primary" />
        )}
      </div>

      <div
        className={cn(
          "max-w-[75%] rounded-lg px-4 py-3 text-sm leading-relaxed",
          isUser
            ? "bg-primary text-primary-foreground"
            : "border border-border bg-card"
        )}
      >
        <p className="whitespace-pre-wrap">{message.content}</p>
        {!isUser && <SourceCitations citations={message.citations} />}
      </div>
    </div>
  );
}
