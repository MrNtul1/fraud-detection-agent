"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api-client";
import { Card, KpiCard, Skeleton, ErrorAlert, EmptyState, DecisionBadge } from "@/components/ui";
import { useFraudStream } from "@/lib/use-fraud-stream";

function fmtCurrency(n: number) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);
}

export function OverviewView() {
  const statsQuery = useQuery({ queryKey: ["stats"], queryFn: api.getStats });
  const patternsQuery = useQuery({ queryKey: ["patterns"], queryFn: api.getPatterns });
  const { alerts, connected } = useFraudStream();

  if (statsQuery.isPending) {
    return (
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <Skeleton key={i} className="h-24" />
        ))}
      </div>
    );
  }

  if (statsQuery.isError) {
    return <ErrorAlert message={statsQuery.error.message} onRetry={() => statsQuery.refetch()} />;
  }

  const stats = statsQuery.data;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <KpiCard label="Total transaction value" value={fmtCurrency(stats.total_value)} />
        <KpiCard label="Total fraud value" value={fmtCurrency(stats.fraud_value)} accent="fraud" />
        <KpiCard label="Fraud transactions" value={String(stats.fraud_count)} accent="fraud" />
        <KpiCard label="Suspicious transactions" value={String(stats.suspicious_count)} accent="suspicious" />
      </div>

      <div className="grid md:grid-cols-2 gap-4">
        <Card>
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-medium text-neutral-300">Decision distribution</h2>
          </div>
          <div className="space-y-2">
            {Object.entries(stats.decision_distribution).map(([decision, count]) => {
              const total = stats.fraud_count + stats.suspicious_count + stats.safe_count || 1;
              const pct = Math.round((count / total) * 100);
              return (
                <div key={decision} className="flex items-center gap-3">
                  <div className="w-28 shrink-0">
                    <DecisionBadge decision={decision as "SAFE" | "SUSPICIOUS" | "FRAUD"} />
                  </div>
                  <div className="flex-1 h-2 rounded-full bg-neutral-800 overflow-hidden">
                    <div
                      className={
                        decision === "FRAUD"
                          ? "h-full bg-red-500"
                          : decision === "SUSPICIOUS"
                          ? "h-full bg-amber-500"
                          : "h-full bg-emerald-500"
                      }
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                  <span className="font-mono text-xs text-neutral-400 w-16 text-right">
                    {count} ({pct}%)
                  </span>
                </div>
              );
            })}
          </div>
        </Card>

        <Card>
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-medium text-neutral-300">Live fraud alerts</h2>
            <span className={`text-xs font-mono ${connected ? "text-emerald-400" : "text-neutral-500"}`}>
              {connected ? "● streaming" : "○ connecting"}
            </span>
          </div>
          {alerts.length === 0 ? (
            <EmptyState title="No fraud alerts yet" hint="New FRAUD-decision transactions will appear here as they arrive" />
          ) : (
            <ul className="space-y-2 max-h-56 overflow-y-auto">
              {alerts.map((tx) => (
                <li key={tx.id} className="flex items-center justify-between text-xs font-mono border-b border-neutral-800 pb-2">
                  <span className="text-neutral-400">{tx.user_id}</span>
                  <span className="text-neutral-300">{tx.transaction_country}</span>
                  <span className="text-red-400">${tx.amount.toLocaleString()}</span>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>

      <Card>
        <h2 className="text-sm font-medium text-neutral-300 mb-3">Pattern insights</h2>
        {patternsQuery.isPending && <Skeleton className="h-16" />}
        {patternsQuery.isError && <ErrorAlert message={patternsQuery.error.message} />}
        {patternsQuery.data && patternsQuery.data.length === 0 && (
          <EmptyState title="No patterns detected yet" hint="Sync more transactions to surface geographic or amount clusters" />
        )}
        {patternsQuery.data && patternsQuery.data.length > 0 && (
          <ul className="space-y-2">
            {patternsQuery.data.map((p, i) => (
              <li key={i} className="flex items-center justify-between text-sm">
                <span className="text-neutral-300">{p.detail}</span>
                <span className="text-xs text-neutral-500">{p.type} · {p.severity}</span>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
