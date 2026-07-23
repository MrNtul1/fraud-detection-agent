# Fraud Dashboard Frontend (Next.js rebuild)

Replaces the old Vite + React + shadcn dashboard. Plain Tailwind primitives, no shadcn.

## Setup
```
cp .env.local.example .env.local   # point NEXT_PUBLIC_API_BASE_URL at your backend
npm install
npm run dev
```

## Test / build
```
npm test
npm run build
```

## Structure
- `app/` — routes: Overview (`/`), Investigation, Performance (metrics), Settings
- `features/` — one folder per view, owns its data fetching + UI
- `lib/api-client.ts` — typed fetch client, validates every response with zod (`lib/schemas.ts`)
- `lib/use-fraud-stream.ts` — SSE hook for live FRAUD alerts on the Overview page
- `components/ui.tsx` — shared primitives (Card, KpiCard, DecisionBadge, Skeleton, ErrorAlert, EmptyState, Button)
- `tests/` — Vitest + Testing Library

## Notes / things to revisit
- Polling fallback is every 15s via React Query (`lib/query-provider.tsx`); SSE handles live fraud alerts separately. Tune both if your data volume is higher than the synthetic generator's.
- The precision/recall shown on the Performance page comes from a backend flag `is_simulated: true` — the UI surfaces this as a visible warning banner. Don't remove that banner without wiring up real ground-truth labels first.
