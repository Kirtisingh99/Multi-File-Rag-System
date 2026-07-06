import { Layout } from "@/components/Layout";
import { FileDropzone } from "@/components/FileDropzone";
import { DocumentCard } from "@/components/DocumentCard";
import { Spinner } from "@/components/ui/spinner";
import { useDocuments } from "@/hooks/useDocuments";

export function DocumentsPage() {
  const { documents, loading, uploading, error, upload, remove, reindex } =
    useDocuments();

  return (
    <Layout title="Documents" subtitle="Upload and manage your knowledge base">
      <div className="h-full overflow-y-auto px-8 py-6">
        <div className="mx-auto max-w-3xl space-y-6">
          <FileDropzone
            uploading={uploading}
            onFiles={(files) => void upload(files).catch(() => undefined)}
          />

          {error && (
            <div className="rounded-md border border-destructive/40 bg-destructive/10 px-4 py-2 text-sm text-red-400">
              {error}
            </div>
          )}

          <div>
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-sm font-semibold text-muted-foreground">
                {documents.length} document{documents.length !== 1 ? "s" : ""}
              </h2>
              {loading && <Spinner className="text-muted-foreground" />}
            </div>

            {documents.length === 0 && !loading ? (
              <p className="rounded-lg border border-dashed border-border py-10 text-center text-sm text-muted-foreground">
                No documents yet. Upload files above to get started.
              </p>
            ) : (
              <div className="space-y-3">
                {documents.map((doc) => (
                  <DocumentCard
                    key={doc.id}
                    document={doc}
                    onDelete={(id) => void remove(id)}
                    onReindex={(id) => void reindex(id)}
                  />
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </Layout>
  );
}
