# Frontend Handoff — t_d53ffee8

**Date:** 2026-05-11T08:XX:XXZ
**Task:** Fix initial parcel fetch on mount (QA BLOCK t_05f59133)

## What was built / changed

**1 file changed** — `frontend/src/App.tsx`:

- **Line 44:** `const prevFiltersRef = useRef<FilterState | null>(null);`
  - Previously: `const prevFiltersRef = useRef(debouncedFilters);`
  - Root cause: `prevFiltersRef` was initialized to the same `INITIAL_FILTERS` object reference as `debouncedFilters`, so the comparison `debouncedFilters !== prevFiltersRef.current` evaluated to `false` on first render, skipping the initial fetch.
  - Fix: initialize to `null` so the first comparison always evaluates to different references, triggering the initial `loadParcels(INITIAL_FILTERS)`. After the fetch, `prevFiltersRef.current` is set to `debouncedFilters`, preserving the debounced filter refetch behavior for subsequent changes.

## Verification

| Check | Result |
|---|---|
| `bun run typecheck` | PASS |
| `bun run build` | PASS (955 kB chunk warning — pre-existing, not caused by this change) |
| Backend `/health` | 200 OK (via live uvicorn + Vite proxy) |
| Vite dev proxy | Serves HTML, proxies `/health` correctly |
| Browser smoke | NOT RUN (Chrome unavailable in worker — same limitation as QA) |

## Acceptance criteria

### FIXED: Initial parcel fetch on mount
- On mount, `debouncedFilters` is `INITIAL_FILTERS`, `prevFiltersRef.current` is `null`.
- `debouncedFilters !== prevFiltersRef.current` → `true` → `loadParcels(INITIAL_FILTERS)` fires.
- `prevFiltersRef.current` is then set to `debouncedFilters`, so subsequent renders with unchanged filters do NOT refetch.

### PRESERVED: Debounced filter refetch
- When `debouncedFilters` changes due to user filter interaction, `debouncedFilters !== prevFiltersRef.current` is `true` → refetch fires.
- When filters haven't changed (stale debounce re-render), comparison is `false` → no redundant fetch.

## Gaps / known issues

- Browser visual smoke (MapLibre render + network tab verification) needs Chrome. The `agent-browser` environment lacks it. A QA worker with Playwright/Chrome should confirm the map loads parcels on initial navigation.
- Large bundle size warning (955 kB) is pre-existing from MapLibre + dependencies.

## Files touched

- `frontend/src/App.tsx` — one-line change: `useRef(debouncedFilters)` → `useRef<FilterState | null>(null)`
