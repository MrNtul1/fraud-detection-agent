"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api-client";
import { Card, Button, Skeleton, ErrorAlert } from "@/components/ui";

export function SettingsView() {
  const queryClient = useQueryClient();
  const statusQuery = useQuery({ queryKey: ["llm-key-status"], queryFn: api.getLlmKeyStatus });
  const [provider, setProvider] = useState("openai");
  const [apiKey, setApiKey] = useState("");

  const saveMutation = useMutation({
    mutationFn: () => api.setLlmKey(provider, apiKey),
    onSuccess: () => {
      setApiKey("");
      queryClient.invalidateQueries({ queryKey: ["llm-key-status"] });
    },
  });

  const clearMutation = useMutation({
    mutationFn: api.clearLlmKey,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["llm-key-status"] }),
  });

  return (
    <div className="max-w-xl space-y-4">
      <Card>
        <h2 className="text-sm font-medium text-neutral-300 mb-4">LLM provider key</h2>

        {statusQuery.isPending && <Skeleton className="h-10" />}
        {statusQuery.isError && <ErrorAlert message={statusQuery.error.message} />}
        {statusQuery.data && (
          <div className="mb-4 flex items-center justify-between rounded border border-neutral-800 px-3 py-2 text-sm">
            <span className="text-neutral-400">
              {statusQuery.data.configured
                ? `${statusQuery.data.provider}: ${statusQuery.data.masked_key}`
                : "No key configured"}
            </span>
            {statusQuery.data.configured && (
              <Button variant="danger" onClick={() => clearMutation.mutate()} disabled={clearMutation.isPending}>
                Remove
              </Button>
            )}
          </div>
        )}

        <div className="space-y-3">
          <div>
            <label className="block text-xs text-neutral-500 mb-1">Provider</label>
            <select
              value={provider}
              onChange={(e) => setProvider(e.target.value)}
              className="w-full rounded border border-neutral-700 bg-neutral-900 px-3 py-2 text-sm text-neutral-200 focus:outline-none focus:ring-1 focus:ring-amber-500"
            >
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic</option>
              <option value="openrouter">OpenRouter</option>
              <option value="gemini">Gemini</option>
            </select>
          </div>
          <div>
            <label className="block text-xs text-neutral-500 mb-1">API key</label>
            <input
              type="password"
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              placeholder="sk-..."
              className="w-full rounded border border-neutral-700 bg-neutral-900 px-3 py-2 text-sm text-neutral-200 placeholder:text-neutral-600 focus:outline-none focus:ring-1 focus:ring-amber-500"
            />
          </div>
          {saveMutation.isError && <ErrorAlert message={saveMutation.error.message} />}
          <Button
            onClick={() => saveMutation.mutate()}
            disabled={!apiKey.trim() || saveMutation.isPending}
          >
            {saveMutation.isPending ? "Saving..." : "Save key"}
          </Button>
        </div>
      </Card>
    </div>
  );
}
