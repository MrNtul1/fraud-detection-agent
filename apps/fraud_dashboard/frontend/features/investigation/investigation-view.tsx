"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api-client";
import { Card, Skeleton, ErrorAlert, EmptyState, DecisionBadge } from "@/components/ui";

const DECISIONS = ["ALL", "FRAUD", "SUSPICIOUS", "SAFE"] as const;

export function InvestigationView() {
  const [decision, setDecision] = useState<string>("ALL");
  const [country, setCountry] = useState<string>("");

  const query = useQuery({
    queryKey: ["transactions", decision, country],
    queryFn: () => api.getTransactions({ decision, country: country || undefined, limit: 100 }),
  });

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-3">
        <div className="flex gap-1">
          {DECISIONS.map((d) => (
            <button
              key={d}
              onClick={() => setDecision(d)}
              className={`rounded px-3 py-1.5 text-sm transition ${
                decision === d
                  ? "bg-neutral-800 text-neutral-100"
                  : "text-neutral-400 hover:bg-neutral-900"
              }`}
            >
              {d}
            </button>
          ))}
        </div>
        <input
          value={country}
          onChange={(e) => setCountry(e.target.value.toUpperCase())}
          placeholder="Filter by country (e.g. NGA)"
          maxLength={3}
          className="rounded border border-neutral-700 bg-neutral-900 px-3 py-1.5 text-sm text-neutral-200 placeholder:text-neutral-600 focus:outline-none focus:ring-1 focus:ring-amber-500"
        />
      </div>

      <Card className="p-0 overflow-hidden">
        {query.isPending && (
          <div className="p-5 space-y-2">
            {Array.from({ length: 6 }).map((_, i) => (
              <Skeleton key={i} className="h-8" />
            ))}
          </div>
        )}
        {query.isError && (
          <div className="p-5">
            <ErrorAlert message={query.error.message} onRetry={() => query.refetch()} />
          </div>
        )}
        {query.data && query.data.length === 0 && (
          <div className="p-5">
            <EmptyState title="No transactions match these filters" hint="Try a different decision or country filter" />
          </div>
        )}
        {query.data && query.data.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-neutral-900/80 text-neutral-500 text-xs uppercase tracking-wide">
                <tr>
                  <th className="text-left px-4 py-2 font-medium">ID</th>
                  <th className="text-left px-4 py-2 font-medium">User</th>
                  <th className="text-right px-4 py-2 font-medium">Amount</th>
                  <th className="text-left px-4 py-2 font-medium">Route</th>
                  <th className="text-right px-4 py-2 font-medium">Score</th>
                  <th className="text-left px-4 py-2 font-medium">Decision</th>
                </tr>
              </thead>
              <tbody className="font-mono">
                {query.data.map((tx) => (
                  <tr key={tx.id} className="border-t border-neutral-800 hover:bg-neutral-900/50">
                    <td className="px-4 py-2 text-neutral-500">{tx.id}</td>
                    <td className="px-4 py-2 text-neutral-300">{tx.user_id}</td>
                    <td className="px-4 py-2 text-right text-neutral-200">
                      ${tx.amount.toLocaleString()}
                    </td>
                    <td className="px-4 py-2 text-neutral-400">
                      {tx.user_country} → {tx.transaction_country}
                    </td>
                    <td className="px-4 py-2 text-right text-neutral-400">{tx.total_score}</td>
                    <td className="px-4 py-2">
                      <DecisionBadge decision={tx.decision} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}
