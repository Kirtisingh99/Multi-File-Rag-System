import { useEffect, useState } from "react";
import { Save } from "lucide-react";
import { Layout } from "@/components/Layout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import { Select } from "@/components/ui/select";
import { Spinner } from "@/components/ui/spinner";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useSettings } from "@/hooks/useSettings";
import type { RetrievalSettings } from "@/services/types";

const EMBEDDING_MODELS = [
  "sentence-transformers/all-MiniLM-L6-v2",
  "sentence-transformers/all-mpnet-base-v2",
  "BAAI/bge-small-en-v1.5",
];

export function SettingsPage() {
  const { settings, loading, saving, message, error, save } = useSettings();
  const [form, setForm] = useState<RetrievalSettings | null>(null);

  useEffect(() => {
    if (settings) setForm(settings);
  }, [settings]);

  if (loading || !form) {
    return (
      <Layout title="Settings">
        <div className="flex h-full items-center justify-center">
          <Spinner className="h-6 w-6 text-primary" />
        </div>
      </Layout>
    );
  }

  const update = <K extends keyof RetrievalSettings>(
    key: K,
    value: RetrievalSettings[K]
  ) => setForm((prev) => (prev ? { ...prev, [key]: value } : prev));

  return (
    <Layout title="Settings" subtitle="Tune retrieval, embeddings, and the LLM">
      <div className="h-full overflow-y-auto px-8 py-6">
        <div className="mx-auto max-w-2xl space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Retrieval</CardTitle>
              <CardDescription>
                Control how documents are chunked and how many chunks feed the answer.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Label>Chunk size</Label>
                  <span className="text-sm text-muted-foreground">{form.chunk_size}</span>
                </div>
                <Slider
                  min={200}
                  max={2000}
                  step={100}
                  value={form.chunk_size}
                  onChange={(e) => update("chunk_size", Number(e.target.value))}
                />
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Label>Chunk overlap</Label>
                  <span className="text-sm text-muted-foreground">{form.chunk_overlap}</span>
                </div>
                <Slider
                  min={0}
                  max={500}
                  step={25}
                  value={form.chunk_overlap}
                  onChange={(e) => update("chunk_overlap", Number(e.target.value))}
                />
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Label>Top-K retrieved chunks</Label>
                  <span className="text-sm text-muted-foreground">{form.top_k}</span>
                </div>
                <Slider
                  min={1}
                  max={12}
                  step={1}
                  value={form.top_k}
                  onChange={(e) => update("top_k", Number(e.target.value))}
                />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Models</CardTitle>
              <CardDescription>
                Choose the embedding model and the local LLM provider.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label>Embedding model</Label>
                <Select
                  value={form.embedding_model}
                  onChange={(e) => update("embedding_model", e.target.value)}
                >
                  {EMBEDDING_MODELS.map((m) => (
                    <option key={m} value={m}>
                      {m}
                    </option>
                  ))}
                </Select>
                <p className="text-xs text-muted-foreground">
                  Changing this requires re-indexing existing documents.
                </p>
              </div>

              <div className="space-y-2">
                <Label>LLM provider</Label>
                <Select
                  value={form.llm_provider}
                  onChange={(e) => update("llm_provider", e.target.value)}
                >
                  <option value="ollama">Ollama</option>
                  <option value="openai_compatible">OpenAI-compatible (LM Studio, vLLM)</option>
                </Select>
              </div>

              <div className="space-y-2">
                <Label>LLM model</Label>
                <Input
                  value={form.llm_model}
                  onChange={(e) => update("llm_model", e.target.value)}
                  placeholder="e.g. llama3.2"
                />
              </div>
            </CardContent>
          </Card>

          <div className="flex items-center gap-3">
            <Button onClick={() => void save(form)} disabled={saving}>
              {saving ? <Spinner /> : <Save className="h-4 w-4" />}
              Save settings
            </Button>
            {message && <span className="text-sm text-emerald-400">{message}</span>}
            {error && <span className="text-sm text-red-400">{error}</span>}
          </div>
        </div>
      </div>
    </Layout>
  );
}
