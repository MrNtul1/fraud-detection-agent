import { describe, it, expect, vi, beforeEach } from "vitest";
import { api, ApiError } from "@/lib/api-client";

function mockFetch(body: unknown, ok = true, status = 200) {
  global.fetch = vi.fn().mockResolvedValue({
    ok,
    status,
    json: async () => body,
  }) as unknown as typeof fetch;
}

describe("api client", () => {
  beforeEach(() => vi.resetAllMocks());

  it("parses a valid stats response", async () => {
    mockFetch({
      total_value: 100,
      fraud_value: 20,
      fraud_count: 2,
      suspicious_count: 1,
      safe_count: 7,
      decision_distribution: { FRAUD: 2, SUSPICIOUS: 1, SAFE: 7 },
    });
    const stats = await api.getStats();
    expect(stats.fraud_count).toBe(2);
  });

  it("throws ApiError with a friendly message on 500", async () => {
    mockFetch({}, false, 500);
    await expect(api.getStats()).rejects.toBeInstanceOf(ApiError);
  });

  it("throws when the response doesn't match the schema", async () => {
    mockFetch({ unexpected: "shape" });
    await expect(api.getStats()).rejects.toThrow(/unexpected shape/);
  });
});
