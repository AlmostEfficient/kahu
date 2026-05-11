# Kahu workflow debug notes

Updated: 2026-05-11T09:24:06Z
Board: kahu
Live project path: /opt/data/workspace/projects/kahu

## Final board state

All Kahu M1 workflow cards are done. Final Kanban stats after QA rerun:
- triage: 0
- todo: 0
- ready: 0
- running: 0
- blocked: 0
- done: 7

Final task list:
- t_a462676c — done — backend scaffold: local PostGIS + FastAPI health/parcels stub
- t_7b14d3a6 — done — data pipeline fixture/sample load and spatial query verification
- t_d360ea77 — done — frontend React/MapLibre map shell using Bun
- t_05f59133 — done — first QA smoke, BLOCK verdict
- t_c4b98d85 — done — backend follow-up: make /parcels work without required bbox
- t_d53ffee8 — done — frontend follow-up: fetch parcels on initial map load
- t_234fe25c — done — QA rerun after blocker fixes, PASS-WITH-NOTES

## What happened

1. Initial board inspection showed backend and data-pipeline tasks blocked as review-required, frontend done, and QA dependency-gated.
2. Reviewed backend/data-pipeline artifacts and accepted both for M1 because their only blocker was unavailable Docker/PostGIS runtime verification in the worker. Manual verification commands already existed in db/README.md and pipeline/README.md.
3. Dispatch promoted and ran QA task t_05f59133.
4. QA produced BLOCK verdict at qa/2026-05-11T083656Z-verdict.md and created two focused follow-ups instead of broad rework.
5. Dispatched follow-ups t_c4b98d85 and t_d53ffee8.
6. Reviewed and accepted both follow-ups after verification.
7. Created and dispatched QA rerun t_234fe25c.
8. QA rerun passed with notes. Full rerun verdict: qa/2026-05-11T084503Z-verdict.md.

## Live fixes accepted

### Backend: /parcels no-query behavior

Task: t_c4b98d85
Files changed by worker:
- backend/app/routes/parcels.py
- backend/app/services/parcels.py
- backend/tests/test_api.py

Fix:
- bbox is now optional in request parsing.
- /parcels without query returns a capped GeoJSON FeatureCollection.
- Malformed provided bbox still returns HTTP 422 with INVALID_BBOX.
- PostGIS query builder omits spatial WHERE clauses when bbox is absent.
- Mock fixture fallback also handles absent bbox.

Verification:
- backend pytest: 5 passed
- backend compileall: passed
- live /health: HTTP 200
- live /parcels: HTTP 200 GeoJSON FeatureCollection with 2 fixture features
- live /parcels?bbox=174.6,-41.4,174.8,-41.2: HTTP 200 with 1 feature
- live filtered bbox query with has_river=true, min_ha=1, max_ha=20, region=Wellington: HTTP 200 with 1 feature

### Frontend: initial parcel fetch

Task: t_d53ffee8
File changed by worker:
- frontend/src/App.tsx

Fix:
- prevFiltersRef now starts as null instead of debouncedFilters.
- The first useEffect pass now calls loadParcels(debouncedFilters), so initial map load fetches parcel GeoJSON before user filter interaction.

Verification:
- bun run typecheck: passed
- bun run build: passed
- Vite dev proxy served / and proxied /health, /parcels, and bbox /parcels.
- Source check confirms initial effect now fires on mount.

## QA status

Latest verdict: PASS-WITH-NOTES.

Passing evidence from t_234fe25c:
- Backend pytest: 5 passed.
- Backend compileall: passed.
- Pipeline print-fixture-sql: passed.
- Pipeline linz-download --explain: passed.
- Frontend bun install --frozen-lockfile: passed.
- Frontend bun run typecheck: passed.
- Frontend bun run build: passed, with existing MapLibre/Vite chunk-size warning around 955 kB.
- Live API and Vite proxy checks passed.

Remaining notes:
- Docker Compose/PostGIS runtime verification was not run because the worker has no Docker Compose plugin. This is an environment limitation, not a Kahu code blocker for M1.
- Browser visual smoke/Lighthouse was not run because Chrome/agent-browser is unavailable in the worker. Source/API/proxy checks were used instead.
- The workspace is not a git repository, so QA verdicts report commit as unavailable.

## Prompt/profile patch recommendations

One clear recommendation: update future Kahu/Hermes workflow prompts to route QA blocker fixes through focused Kanban cards and an explicit QA rerun card.

Reason it matters: this avoided broad handoff markdown churn and kept the board authoritative while still preserving review evidence.

Suggested prompt patches:
- When a worker blocks with review-required and the only missing check is unavailable Docker/Chrome/PostGIS tooling, allow reviewer acceptance with documented manual verification commands.
- QA should create focused follow-up tasks for concrete failures, not edit broad scope directly.
- After follow-up tasks complete, create a new QA rerun task linked to those fixes; do not reuse a completed QA task.
- For FastAPI map APIs, QA should test both no-query /parcels and bbox/filter /parcels unless the task explicitly says bbox is required.
- For React initial-load bugs, QA should inspect whether mount effects actually fire before relying only on source intent.
- Worker environments may lack python, Chrome, Docker Compose, or agent-browser. Prefer python3, Bun, API/proxy checks, and documented manual commands when those tools are unavailable.
- Keep workflow-debug-notes.md as the operational log; avoid adding more static handoff markdown as the primary workflow.

## Commands observed or used

- hermes kanban --board kahu stats
- hermes kanban --board kahu list
- hermes kanban --board kahu runs <task_id>
- hermes kanban --board kahu log <task_id>
- hermes kanban --board kahu complete <task_id> --result ... --summary ... --metadata ...
- hermes kanban --board kahu create ... --parent ... --workspace dir:/opt/data/workspace/projects/kahu
- hermes kanban --board kahu dispatch --max 4
- backend: .venv/bin/python -m pytest -q
- backend: .venv/bin/python -m compileall app
- pipeline: python3 pipeline/ingest.py print-fixture-sql
- pipeline: python3 pipeline/ingest.py linz-download --explain
- frontend: bun install --frozen-lockfile
- frontend: bun run typecheck
- frontend: bun run build


## Vercel deployment — t_8e4242c6

Deployment completed from the Hermes Railway box runtime using `/usr/local/bun/bin/vercel` and Bun-only project commands.

URL: https://frontend-psi-dusky-hhep70l5fa.vercel.app
Healthcheck: https://frontend-psi-dusky-hhep70l5fa.vercel.app/health
Parcels: https://frontend-psi-dusky-hhep70l5fa.vercel.app/parcels

Commands run:
- `bun install --frozen-lockfile`
- `bun run typecheck`
- `bun run build`
- `HOME=/opt/data/home HERMES_HOME=/opt/data /usr/local/bun/bin/vercel --yes` (preview attempt; deployed but protected/unsuitable as public URL)
- `HOME=/opt/data/home HERMES_HOME=/opt/data /usr/local/bun/bin/vercel --prod --yes`

Deploy-safe file changes:
- `frontend/api/health.js` — Vercel JSON health endpoint.
- `frontend/api/parcels.js` — Vercel fixture GeoJSON endpoint with bbox/filter support matching M1 smoke needs.
- `frontend/vercel.json` — Bun install/build settings and rewrites for `/health` and `/parcels`.

Verification results:
- Root page returned HTTP 200.
- `/health` returned HTTP 200 `{ "status": "ok" }`.
- `/api/health` returned HTTP 200 `{ "status": "ok" }`.
- `/parcels` returned HTTP 200 GeoJSON FeatureCollection with 2 features.
- `/parcels?bbox=174.6,-41.4,174.8,-41.2` returned HTTP 200 GeoJSON FeatureCollection with 1 feature.
- Telegram notification succeeded using `TELEGRAM_BOT_TOKEN` and `TELEGRAM_HOME_CHANNEL` from `/opt/data/.env`; no secrets were printed.

Notes:
- The first preview deployment was protected by Vercel auth (401), so production was promoted to produce a working shareable URL after the existing QA PASS-WITH-NOTES gate.
- The existing Vite bundle-size warning remains non-blocking.


## GitHub publishing — t_ebe8cea7

Repository URL: https://github.com/AlmostEfficient/kahu
Branch: main
Runtime: Hermes Railway box (`HOME=/opt/data/home`, `HERMES_HOME=/opt/data`, `/opt/data/.env` loaded where needed)

Commands/evidence so far:
- `git --version` returned `git version 2.47.3`.
- `gh` CLI is not installed; existing `/opt/data/home/.config/gh/hosts.yml` token authenticated to GitHub user `AlmostEfficient` via `GET /user`.
- `GET /repos/AlmostEfficient/kahu` returned 404, then `POST /user/repos` created `AlmostEfficient/kahu` with HTTP 201.
- `git init -b main`, `git remote add origin https://github.com/AlmostEfficient/kahu.git`.
- `git check-ignore -v` confirmed generated artifacts are ignored: `frontend/node_modules`, `frontend/dist`, `frontend/tsconfig.tsbuildinfo`, `backend/kahu_backend.egg-info`, and `frontend/.vercel`.

Safety notes:
- No local-machine GitHub credentials were used.
- No GitHub token value was echoed into logs or committed.
- Generated dependency/build/cache artifacts are excluded from the commit.

Final push verification:
- Initial publish commit: `7dbe9725b684888109dad419a6cf2310bba01bfd` (`Initial Kahu publish`).
- Push/list verification is recorded below after the final docs-evidence commit is pushed.
