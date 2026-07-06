import { useCallback, useEffect, useState } from "react";
import { api } from "@/services/api";
import type { DocumentMetadata } from "@/services/types";

/** Manages the document list: loading, uploading, deleting, reindexing. */
export function useDocuments() {
  const [documents, setDocuments] = useState<DocumentMetadata[]>([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setDocuments(await api.listDocuments());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load documents");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const upload = useCallback(
    async (files: File[]) => {
      setUploading(true);
      setError(null);
      try {
        const result = await api.uploadDocuments(files);
        await refresh();
        return result;
      } catch (e) {
        setError(e instanceof Error ? e.message : "Upload failed");
        throw e;
      } finally {
        setUploading(false);
      }
    },
    [refresh]
  );

  const remove = useCallback(
    async (id: string) => {
      await api.deleteDocument(id);
      await refresh();
    },
    [refresh]
  );

  const reindex = useCallback(
    async (id: string) => {
      await api.reindexDocument(id);
      await refresh();
    },
    [refresh]
  );

  return { documents, loading, uploading, error, refresh, upload, remove, reindex };
}
