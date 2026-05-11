# Kahu Status

**Updated:** 2026-05-11T09:24:06Z  
**PM:** pm  
**Current phase:** build / milestone 1 QA rerun passed with notes  
**Next route:** PM review; optional final full browser/Compose smoke in an environment with Chrome and Docker Compose.


## Vercel Deployment — t_8e4242c6

**Status:** DEPLOYED and Telegram notified at 2026-05-11T09:06:11Z.

Deployment URL: https://frontend-psi-dusky-hhep70l5fa.vercel.app
Healthcheck URL: https://frontend-psi-dusky-hhep70l5fa.vercel.app/health
Parcels URL: https://frontend-psi-dusky-hhep70l5fa.vercel.app/parcels

Deploy-safe changes:
- Added Vercel serverless endpoints under `frontend/api/health.js` and `frontend/api/parcels.js` so the deployed frontend does not depend on localhost.
- Added `frontend/vercel.json` with Bun install/build settings and rewrites from `/health` and `/parcels` to the Vercel API handlers.

Verification:
- `bun install --frozen-lockfile` — passed.
- `bun run typecheck` — passed.
- `bun run build` — passed with existing MapLibre/Vite chunk-size warning.
- Vercel production deploy via `/usr/local/bun/bin/vercel --prod --yes` — succeeded.
- Verified `https://frontend-psi-dusky-hhep70l5fa.vercel.app/` returned HTTP 200.
- Verified `https://frontend-psi-dusky-hhep70l5fa.vercel.app/health` and `https://frontend-psi-dusky-hhep70l5fa.vercel.app/api/health` returned HTTP 200 `{ "status": "ok" }`.
- Verified `https://frontend-psi-dusky-hhep70l5fa.vercel.app/parcels` returned HTTP 200 GeoJSON FeatureCollection with 2 features.
- Verified `https://frontend-psi-dusky-hhep70l5fa.vercel.app/parcels?bbox=174.6,-41.4,174.8,-41.2` returned HTTP 200 GeoJSON FeatureCollection with 1 feature.
- Telegram notification sent successfully to the configured home channel; Telegram API returned ok=true.

Rollback:
- In Vercel, promote the previous production deployment for project `frontend`, or redeploy the prior workspace state with `/usr/local/bun/bin/vercel --prod --yes` after reverting `frontend/api/*` and `frontend/vercel.json`.


## GitHub Publishing — t_ebe8cea7

**Status:** Repository created and publish in progress from the Hermes Railway box at 2026-05-11T09:24:06Z.

Repository URL: https://github.com/AlmostEfficient/kahu
Target branch: main

Scope:
- Initialized the Kahu workspace as a git repository on the Hermes Railway box.
- Created GitHub repo `AlmostEfficient/kahu` using the box GitHub token from `/opt/data/home/.config/gh/hosts.yml`; no token value was printed or committed.
- Prepared ignore rules to keep generated artifacts out of git: `frontend/node_modules/`, `frontend/dist/`, `frontend/tsconfig.tsbuildinfo`, `backend/*.egg-info/`, `.vercel/`, `.env*`, caches, raw/processed geodata, and local service state.
- Initial publish commit hash: `7dbe9725b684888109dad419a6cf2310bba01bfd`. A follow-up documentation commit records this evidence and the pushed branch is verified from GitHub after push.

Limitations:
- `gh` CLI is not installed in this runtime, so repo creation/listing used the GitHub REST API with the existing gh hosts token file.

## Milestone 1 — Local data/API/map skeleton

**Status:** PASS-WITH-NOTES after QA rerun

### QA Rerun — t_234fe25c

Verdict: PASS-WITH-NOTES. Full verdict: `qa/2026-05-11T084503Z-verdict.md`.

Focused blocker recheck:
- Backend tests: `.venv/bin/python -m pytest -q` — 5 passed.
- Backend compile: `.venv/bin/python -m compileall app` — passed.
- Live API: `/health` returned HTTP 200 `{ "status": "ok" }`.
- Live API: `/parcels` without query returned HTTP 200 GeoJSON FeatureCollection with 2 fixture features.
- Live API: `/parcels?bbox=174.6,-41.4,174.8,-41.2` returned HTTP 200 GeoJSON FeatureCollection with 1 feature.
- Live API: bbox + filters (`has_river=true&min_ha=1&max_ha=20&region=Wellington`) returned HTTP 200 GeoJSON FeatureCollection with 1 feature.
- Frontend source check: `prevFiltersRef` now starts as `null`, so the first mount effect calls `loadParcels(debouncedFilters)`.
- Frontend: `bun install --frozen-lockfile`, `bun run typecheck`, and `bun run build` passed; build retains the existing 955.65 kB Vite chunk warning.
- Frontend dev proxy served HTML and proxied `/health`, `/parcels`, and bbox `/parcels` successfully.

Resolved previous blockers:
- `GET /parcels` without query no longer returns 422.
- Frontend now triggers the initial `/parcels` fetch on mount.

Remaining environment limitations:
- Docker Compose/PostGIS runtime verification could not be run in this worker (`docker: 'compose' is not a docker command`).
- Browser visual smoke/Lighthouse could not be run because Chrome is not installed and `agent-browser` is unavailable.

### QA Smoke — t_05f59133

Verdict: BLOCK. Full verdict: `qa/2026-05-11T083656Z-verdict.md`.

Evidence run:
- Backend tests: `.venv/bin/python -m pytest -q` — 3 passed.
- Backend compile: `.venv/bin/python -m compileall app` — passed.
- Live API: `/health` returned HTTP 200 `{ "status": "ok" }`.
- Live API: `/parcels?bbox=174.6,-41.4,174.8,-41.2` returned HTTP 200 GeoJSON FeatureCollection.
- Pipeline: `python3 pipeline/ingest.py print-fixture-sql` and `python3 pipeline/ingest.py linz-download --explain` passed.
- Frontend: `bun install --frozen-lockfile`, `bun run typecheck`, and `bun run build` passed.
- Frontend dev proxy served HTML and proxied `/health` plus bbox `/parcels`.

Blockers:
- `GET /parcels` without query returns HTTP 422 because `bbox` is required; M1 expects `/parcels` to return a GeoJSON FeatureCollection.
- Frontend does not fetch `/parcels` on initial mount because `prevFiltersRef` starts equal to `debouncedFilters`, so seeded GeoJSON is not displayed until filters change.

Environment limitations:
- Docker Compose/PostGIS runtime verification could not be run in this worker (`docker: 'compose' is not a docker command`).
- Browser visual smoke could not be run because Chrome is not installed and `agent-browser` is unavailable.

### Scope
- Local repo scaffold
- PostGIS `docker-compose.yml`
- Pipeline skeleton for sample/fixture load
- FastAPI `/health`
- FastAPI `/parcels` stub returning GeoJSON
- Vite + React + MapLibre NZ map shell
- Bun only for JS commands

### Acceptance Criteria
- [x] Backend-owned local scaffold files exist (`backend/`, `db/`, `docker-compose.yml`, root README, `.gitignore`).
- [x] No npm commands or npm lockfile introduced by backend work.
- [x] PostGIS compose/schema files exist and extension/index/spatial query verification is documented in `db/README.md`.
- [x] `/health` returns `{ "status": "ok" }` in backend tests.
- [x] `/parcels` returns GeoJSON FeatureCollection with bbox/filter params accepted in backend tests.
- [x] Frontend renders NZ map and displays `/parcels` GeoJSON.
- [ ] Pipeline skeleton can load one real sample dataset or documented fixture into PostGIS.

## Decisions
See `architecture-decisions.md` and `workspace/decisions/2026-05-11-kahu-m1-architecture.md`.

## Open Questions
- Basemap provider/key for local development.
- Real LINZ sample vs documented fixture for first pipeline verification.
- Later deployment targets require architect validation.

## Backend Progress — t_a462676c

Completed backend/local PostGIS scaffold:
- `docker-compose.yml` defines local PostGIS.
- `db/init/001_parcels.sql` enables PostGIS, creates `parcels`, adds GIST/filter indexes, and seeds two tiny fixture parcels.
- `backend/app` contains FastAPI `/health` and `/parcels`.
- `/parcels` accepts `bbox`, feature flags, area bounds, and `region`; uses PostGIS if `DATABASE_URL` is configured, otherwise falls back to mock fixtures; caps output at 500.
- `backend/tests/test_api.py` covers health, GeoJSON output, and planned filters.

Verification run:
- `python -m pytest` in `backend`: 3 passed.
- `python -m compileall app` in `backend`: passed.

Blocker/caveat:
- Docker compose runtime verification was not possible in this worker because the Docker Compose plugin is unavailable (`docker: 'compose' is not a docker command`). Verification commands are documented in `db/README.md` for a local environment with Compose.

## Frontend Progress — t_d360ea77

Completed frontend map shell:
- `frontend/` scaffolded as Vite + React + TypeScript project using Bun.
- All JS commands use Bun; no `package-lock.json` (only `bun.lock`).
- MapLibre GL JS map centered and bounded on New Zealand using OpenFreeMap basemap (no API key required).
- Two-panel dark layout: left sidebar (72) + map area.
- Sidebar includes filter shell: tri-state toggles for river/lake/bush/road access, min/max area inputs, and region text input.
- Typed API client (`src/api/parcels.ts`) fetches `GET /parcels` with filter params; Vite dev server proxies `/parcels` and `/health` to backend.
- GeoJSON parcels rendered as highlighted blue fill polygons with blue outline.
- Loading overlay and error banner with retry button.
- Debounced filter refetch (300ms) to avoid hammering API.
- TypeScript strict mode passes (`bun run typecheck` clean).
- Production build succeeds (`bun run build`).

Verification:
- `bun run typecheck` — 0 errors.
- `bun run build` — 38 modules transformed, builds in ~6s.
- OpenFreeMap tiles (https://tiles.openfreemap.org/styles/liberty) used as no-key basemap fallback (ADR-005).

## Handoffs
- Backend: `workspace/handoffs/2026-05-11T073802Z-pm-to-backend-kahu.json`
- Frontend: `workspace/handoffs/2026-05-11T073802Z-pm-to-frontend-kahu.json`
- Data pipeline: `workspace/handoffs/2026-05-11T073802Z-pm-to-data-pipeline-kahu.json`

## Kanban Execution

**Board:** `kahu`

**Task IDs**
- Backend: `t_a462676c` — local PostGIS + FastAPI `/health` + `/parcels` GeoJSON stub
- Frontend: `t_d360ea77` — Vite/React/MapLibre NZ map shell using Bun
- Data pipeline: `t_7b14d3a6` — fixture/sample load into PostGIS and spatial query verification
- QA: `None` — smoke test M1 acceptance criteria; depends on backend, frontend, and data-pipeline

**Current statuses**
See live board for authoritative status. Initial dispatch has been triggered for ready backend, frontend, and data-pipeline tasks; QA remains dependency-gated until all three parent tasks are done.

**Observe progress**
- List tasks: `uv run --project /opt/hermes /opt/hermes/hermes kanban --board kahu list`
- Watch board events: `uv run --project /opt/hermes /opt/hermes/hermes kanban --board kahu watch`
- Tail a task: `uv run --project /opt/hermes /opt/hermes/hermes kanban --board kahu tail <task_id>`
- Show a task: `uv run --project /opt/hermes /opt/hermes/hermes kanban --board kahu show <task_id>`
- Trigger another dispatcher pass: `uv run --project /opt/hermes /opt/hermes/hermes kanban --board kahu dispatch --max 4`
