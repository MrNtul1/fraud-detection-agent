"use client";

import { useQuery } from "@tanstack/react-query";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { api } from "@/lib/api-client";
import { Card, KpiCard, Skeleton, ErrorAlert } from "@/components/ui";

export function MetricsView() {
  const query = useQuery({ queryKey: ["metrics"], queryFn: api.getMetrics });

  if (query.isPending) return <Skeleton className="h-96" />;
  if (query.isError) return <ErrorAlert message={query.error.message} onRetry={() => query.refetch()} />;

  const data = query.data;
  const chartData = data.series.map((p) => ({
    ...p,
    label: new Date(p.bucket).toLocaleDateString(undefined, { month: "short", day: "numeric" }),
  }));

  return (
    <div className="space-y-4">
      {data.is_simulated && (
        <div className="rounded-lg border border-amber-500/30 bg-amber-500/10 px-4 py-2 text-xs text-amber-300">
          Precision and recall shown here are simulated proxy estimates, not computed from labeled
          ground truth. Wire up real fraud labels before treating these as accuracy metrics.
        </div>
      )}

      <div className="grid grid-cols-2 gap-4">
        <KpiCard label="Precision (proxy)" value={`${Math.round(data.current_precision * 100)}%`} />
        <KpiCard label="Recall (proxy)" value={`${Math.round(data.current_recall * 100)}%`} />
      </div>

      <Card>
        <h2 className="text-sm font-medium text-neutral-300 mb-4">Precision / recall over time</h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid stroke="#27272a" strokeDasharray="3 3" />
              <XAxis dataKey="label" stroke="#71717a" fontSize={12} />
              <YAxis stroke="#71717a" fontSize={12} domain={[0, 1]} />
              <Tooltip
                contentStyle={{ background: "#18181b", border: "1px solid #3f3f46", fontSize: 12 }}
              />
              <Line type="monotone" dataKey="precision" stroke="#d9a441" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="recall" stroke="#3f8f5f" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </Card>
    </div>
  );
}
