import { FileText, Trash2, RefreshCw } from "lucide-react";
import type { DocumentMetadata } from "@/services/types";
import { Badge } from "./ui/badge";
import { Button } from "./ui/button";
import { formatBytes, formatTime } from "@/lib/utils";

interface DocumentCardProps {
  document: DocumentMetadata;
  onDelete: (id: string) => void;
  onReindex: (id: string) => void;
}

const STATUS_VARIANT = {
  indexed: "success",
  processing: "warning",
  failed: "destructive",
} as const;

export function DocumentCard({ document, onDelete, onReindex }: DocumentCardProps) {
  return (
    <div className="flex items-center gap-4 rounded-lg border border-border bg-card p-4">
      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md bg-primary/15">
        <FileText className="h-5 w-5 text-primary" />
      </div>

      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2">
          <p className="truncate text-sm font-medium">{document.filename}</p>
          <Badge variant={STATUS_VARIANT[document.status]}>
            {document.status}
          </Badge>
        </div>
        <p className="mt-0.5 text-xs text-muted-foreground">
          {document.file_type.toUpperCase()} · {formatBytes(document.size_bytes)} ·{" "}
          {document.chunk_count} chunks · {formatTime(document.uploaded_at)}
        </p>
        {document.error && (
          <p className="mt-1 text-xs text-red-400">{document.error}</p>
        )}
      </div>

      <div className="flex shrink-0 gap-1">
        <Button
          variant="ghost"
          size="icon"
          title="Re-index"
          onClick={() => onReindex(document.id)}
        >
          <RefreshCw className="h-4 w-4" />
        </Button>
        <Button
          variant="ghost"
          size="icon"
          title="Delete"
          onClick={() => onDelete(document.id)}
        >
          <Trash2 className="h-4 w-4 text-red-400" />
        </Button>
      </div>
    </div>
  );
}
