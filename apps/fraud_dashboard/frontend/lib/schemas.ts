import { z } from "zod";

export const DecisionSchema = z.enum(["SAFE", "SUSPICIOUS", "FRAUD"]);
export type Decision = z.infer<typeof DecisionSchema>;

export const TransactionSchema = z.object({
  id: z.number(),
  user_id: z.string(),
  amount: z.number(),
  user_country: z.string(),
  transaction_country: z.string(),
  amount_score: z.number(),
  country_score: z.number(),
  anomaly_score: z.number(),
  velocity_score: z.number(),
  total_score: z.number(),
  decision: DecisionSchema,
  timestamp: z.string(),
  created_at: z.string(),
});
export type Transaction = z.infer<typeof TransactionSchema>;

export const TransactionListSchema = z.array(TransactionSchema);

export const SyncResultSchema = z.object({
  processed: z.number(),
  fraud: z.number(),
  suspicious: z.number(),
  safe: z.number(),
});
export type SyncResult = z.infer<typeof SyncResultSchema>;

export const DashboardStatsSchema = z.object({
  total_value: z.number(),
  fraud_value: z.number(),
  fraud_count: z.number(),
  suspicious_count: z.number(),
  safe_count: z.number(),
  decision_distribution: z.record(z.string(), z.number()),
});
export type DashboardStats = z.infer<typeof DashboardStatsSchema>;

export const MetricsPointSchema = z.object({
  bucket: z.string(),
  precision: z.number(),
  recall: z.number(),
  volume: z.number(),
});

export const MetricsResponseSchema = z.object({
  current_precision: z.number(),
  current_recall: z.number(),
  is_simulated: z.boolean(),
  series: z.array(MetricsPointSchema),
});
export type MetricsResponse = z.infer<typeof MetricsResponseSchema>;

export const PatternSchema = z.object({
  type: z.string(),
  detail: z.string(),
  impact: z.string(),
  severity: z.enum(["Low", "Medium", "High"]),
});
export type Pattern = z.infer<typeof PatternSchema>;

export const LlmKeyStatusSchema = z.object({
  provider: z.string(),
  configured: z.boolean(),
  masked_key: z.string().nullable(),
});
export type LlmKeyStatus = z.infer<typeof LlmKeyStatusSchema>;
