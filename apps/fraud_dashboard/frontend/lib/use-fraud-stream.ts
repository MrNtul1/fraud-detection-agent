"use client";

import { useEffect, useState } from "react";
import { TransactionSchema, type Transaction } from "./schemas";
import { api } from "./api-client";

/**
 * Subscribes to /api/stream and keeps a rolling list of newly-arrived FRAUD transactions.
 * Falls back gracefully (empty list, no crash) if the backend doesn't support SSE.
 */
export function useFraudStream(maxAlerts = 20) {
  const [alerts, setAlerts] = useState<Transaction[]>([]);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    const source = new EventSource(api.streamUrl());

    source.onopen = () => setConnected(true);
    source.onerror = () => setConnected(false);
    source.onmessage = (event) => {
      try {
        const parsed = TransactionSchema.safeParse(JSON.parse(event.data));
        if (parsed.success) {
          setAlerts((prev) => [parsed.data, ...prev].slice(0, maxAlerts));
        }
      } catch {
        // malformed event, ignore
      }
    };

    return () => source.close();
  }, [maxAlerts]);

  return { alerts, connected };
}
