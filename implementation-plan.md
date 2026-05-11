# Kahu Milestone 1 Implementation Plan

> **For Hermes:** Use subagent-driven-development only after these packets are accepted; implement task-by-task and keep `projects/kahu/status.md` updated.

**Goal:** Build the smallest local skeleton proving Kahu's data/API/map loop: PostGIS, pipeline fixture/load path, FastAPI health/parcels, and Vite MapLibre shell.

**Architecture:** Keep pipeline separate from the request path. Backend serves precomputed parcel rows from PostGIS when available and can fall back to a tiny mocked GeoJSON fixture for integration. Frontend is a dense tool shell, not a polished product, with MapLibre centered on NZ and a future-ready filter sidebar.

**Tech Stack:** Bun, Vite, React, TypeScript, MapLibre GL JS, FastAPI, Python, asyncpg, PostGIS, Docker Compose, GeoPandas/Shapely/GDAL for pipeline skeleton.

---

## Exact First Milestone

**Milestone name:** M1 — Local data/API/map skeleton

**Demoable artifact:** Running locally, the user can start PostGIS, start FastAPI, start the Vite app with Bun, see NZ map bounds, call `/health`, call `/parcels`, and verify a pipeline fixture/sample can create/query a parcel geometry in PostGIS.

**Cut line:** Stop after mocked/tiny seeded GeoJSON integration and verified pipeline skeleton. Do not build auth, saved searches, ownership lookup, production deployment, PMTiles generation, or UI polish.

## Work Breakdown

### 1. Repo scaffold
- Create root structure: `frontend/`, `backend/`, `pipeline/`, `docs/`, `db/`.
- Add root README with Bun-only frontend commands and Python backend/pipeline commands.
- Add `.gitignore` covering Python, Bun, env files, and generated geodata.

### 2. Local PostGIS
- Add `docker-compose.yml` for a PostGIS service.
- Add schema/init SQL for `parcels`, `geometry`, GIST index, region/country/features indexes.
- Add verification command/document showing `CREATE EXTENSION postgis` and one `ST_Intersects` or `ST_DWithin` query.

### 3. Backend scaffold
- Create FastAPI app with `/health`.
- Create `/parcels` route accepting `bbox`, `has_river`, `has_lake`, `has_native_bush`, `has_road_access`, `min_ha`, `max_ha`, `region`.
- Return valid GeoJSON FeatureCollection from fixture/seed data if database is not ready.
- Keep response capped at 500.

### 4. Pipeline skeleton
- Create `pipeline/ingest.py` with CLI entry points for fixture load and future LINZ download/load.
- Include explicit placeholders for LINZ cadastre, LCDB, topo rivers/lakes/roads, and PostGIS load.
- Include a documented fixture path or sample loader that inserts at least one parcel polygon into PostGIS.

### 5. Frontend map shell
- Initialize Vite + React + TypeScript using Bun.
- Add MapLibre map centered on NZ.
- Add minimal dark two-panel layout shell.
- Fetch `/parcels` with current map bbox or a fixed initial NZ bbox.
- Render returned GeoJSON as highlighted polygons.
- Add filter controls as non-polished functional shell where practical.

### 6. Verification
- Backend: `/health` returns ok; `/parcels` returns GeoJSON.
- Database: PostGIS extension, table, indexes, and one spatial query verified.
- Frontend: Bun dev server renders map and GeoJSON layer.
- Pipeline: fixture/sample load path documented and runnable.

## Dependencies / Sequencing
1. Backend and data pipeline may share schema assumptions; backend owns `db/schema.sql` unless architect redirects.
2. Pipeline verifies PostGIS before frontend polish.
3. Frontend may use backend mocked GeoJSON until pipeline fixture is available.
4. QA follows after backend/frontend/pipeline packets report done.

## Non-goals for M1
- Production Supabase connection
- PMTiles generation/upload
- Real full NZ parcel import
- Mobile bottom sheet behavior
- Account features
- Ownership/title lookup
