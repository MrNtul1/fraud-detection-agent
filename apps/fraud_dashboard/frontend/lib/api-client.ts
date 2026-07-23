import { z } from "zod";
import {
  DashboardStatsSchema,
  LlmKeyStatusSchema,
  MetricsResponseSchema,
  PatternSchema,
  SyncResultSchema,
  TransactionListSchema,
  type DashboardStats,
  type LlmKeyStatus,
  type MetricsResponse,
  type Pattern,
  type SyncResult,
  type Transaction,
} from "./schemas";

const BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

function userFacingMessage(status: number): string {
  if (status === 401) return "Authentication required. Please sign in again.";
  if (status === 403) return "You don't have access to this resource.";
  if (status === 404) return "The requested data was not found.";
  if (status >= 500) return "The server had a problem loading this data. Try again.";
  return "That request failed. Try again.";
}

async function request<T>(path: string, schema: z.ZodType<T>, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${BASE_URL}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    });
  } catch {
    throw new ApiError("Couldn't reach the fraud detection API. Check it's running.", 0);
  }

  if (!res.ok) {
    throw new ApiError(userFacingMessage(res.status), res.status);
  }

  const json = await res.json();
  const parsed = schema.safeParse(json);
  if (!parsed.success) {
    console.error("[schema mismatch]", path, parsed.error.flatten());
    throw new ApiError("The API returned data in an unexpected shape.", res.status);
  }
  return parsed.data;
}

export const api = {
  getStats: () => request<DashboardStats>("/api/stats", DashboardStatsSchema),

  getTransactions: (params: { decision?: string; country?: string; limit?: number; offset?: number } = {}) => {
    const qs = new URLSearchParams();
    if (params.decision) qs.set("decision", params.decision);
    if (params.country) qs.set("country", params.country);
    qs.set("limit", String(params.limit ?? 50));
    qs.set("offset", String(params.offset ?? 0));
    return request<Transaction[]>(`/api/transactions?${qs}`, TransactionListSchema);
  },

  getMetrics: () => request<MetricsResponse>("/api/metrics", MetricsResponseSchema),

  getPatterns: () => request<Pattern[]>("/api/patterns", z.array(PatternSchema)),

  sync: (limit = 200) =>
    request<SyncResult>(`/api/sync?limit=${limit}`, SyncResultSchema, { method: "POST" }),

  getLlmKeyStatus: () => request<LlmKeyStatus>("/api/settings/llm-key", LlmKeyStatusSchema),

  setLlmKey: (provider: string, apiKey: string) =>
    request<LlmKeyStatus>("/api/settings/llm-key", LlmKeyStatusSchema, {
      method: "PUT",
      body: JSON.stringify({ provider, api_key: apiKey }),
    }),

  clearLlmKey: () =>
    request<LlmKeyStatus>("/api/settings/llm-key", LlmKeyStatusSchema, { method: "DELETE" }),

  streamUrl: () => `${BASE_URL}/api/stream`,
};
