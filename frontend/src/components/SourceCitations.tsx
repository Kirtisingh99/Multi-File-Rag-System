import { useState } from "react";
import { FileText, ChevronDown } from "lucide-react";
import type { Citation } from "@/services/types";
import { Badge } from "./ui/badge";
import { cn } from "@/lib/utils";

/** Collapsible list of source citations shown under an assistant answer. */
export function SourceCitations({ citations }: { citations: Citation[] }) {
  const [open, setOpen] = useState(false);

  if (citations.length === 0) return null;

  return (
    <div className="mt-3 border-t border-border/60 pt-3">
      <button
        onClick={() => setOpen((v) => !v)}
        className="flex items-center gap-1.5 text-xs font-medium text-muted-foreground transition-colors hover:text-foreground"
      >
        <ChevronDown
          className={cn("h-3.5 w-3.5 transition-transform", open && "rotate-180")}
        />
        {citations.length} source{citations.length > 1 ? "s" : ""}
      </button>

      {open && (
        <ul className="mt-2 space-y-2 animate-fade-in">
          {citations.map((c, i) => (
            <li
              key={c.chunk_id}
              className="rounded-md border border-border/60 bg-background/50 p-3 text-xs"
            >
              <div className="mb-1 flex items-center justify-between gap-2">
                <span className="flex items-center gap-1.5 font-medium text-foreground">
                  <FileText className="h-3.5 w-3.5 text-primary" />
                  [{i + 1}] {c.filename}
                  {c.page != null && (
                    <span className="text-muted-foreground">· p.{c.page}</span>
                  )}
                </span>
                <Badge variant="outline">score {c.score.toFixed(3)}</Badge>
              </div>
              <p className="text-muted-foreground">{c.snippet}</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
