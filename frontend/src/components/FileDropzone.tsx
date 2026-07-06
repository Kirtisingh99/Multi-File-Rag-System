import { useRef, useState } from "react";
import { UploadCloud } from "lucide-react";
import { cn } from "@/lib/utils";
import { Spinner } from "./ui/spinner";

interface FileDropzoneProps {
  onFiles: (files: File[]) => void;
  uploading: boolean;
}

const ACCEPT = ".pdf,.docx,.txt,.md,.markdown";

/** Drag-and-drop upload area with a click-to-browse fallback. */
export function FileDropzone({ onFiles, uploading }: FileDropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);

  const handleFiles = (fileList: FileList | null) => {
    if (!fileList || fileList.length === 0) return;
    onFiles(Array.from(fileList));
  };

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        handleFiles(e.dataTransfer.files);
      }}
      onClick={() => inputRef.current?.click()}
      className={cn(
        "flex cursor-pointer flex-col items-center justify-center gap-3 rounded-lg border-2 border-dashed p-10 text-center transition-colors",
        dragging
          ? "border-primary bg-primary/5"
          : "border-border hover:border-primary/50 hover:bg-accent/40"
      )}
    >
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPT}
        multiple
        hidden
        onChange={(e) => handleFiles(e.target.files)}
      />
      {uploading ? (
        <Spinner className="h-6 w-6 text-primary" />
      ) : (
        <UploadCloud className="h-8 w-8 text-primary" />
      )}
      <div>
        <p className="text-sm font-medium">
          {uploading ? "Uploading & indexing…" : "Drop files here or click to browse"}
        </p>
        <p className="mt-1 text-xs text-muted-foreground">
          PDF, DOCX, TXT, Markdown · multiple files supported
        </p>
      </div>
    </div>
  );
}
