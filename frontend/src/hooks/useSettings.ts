import { useCallback, useEffect, useState } from "react";
import { api } from "@/services/api";
import type { RetrievalSettings } from "@/services/types";

/** Loads and updates the backend retrieval/model settings. */
export function useSettings() {
  const [settings, setSettings] = useState<RetrievalSettings | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getSettings()
      .then(setSettings)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load settings"))
      .finally(() => setLoading(false));
  }, []);

  const save = useCallback(async (next: RetrievalSettings) => {
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      const updated = await api.updateSettings(next);
      setSettings(updated);
      setMessage("Settings saved.");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to save settings");
    } finally {
      setSaving(false);
    }
  }, []);

  return { settings, loading, saving, message, error, save };
}
