# Kahu Architecture Decisions

**Date:** 2026-05-11  
**Status:** accepted for Milestone 1 unless architect flags a blocker

## ADR-001 — Use FastAPI for backend
**Decision:** Backend is FastAPI/Python.  
**Rationale:** Geospatial libraries and pipeline ecosystem are Python-first. The brief explicitly chooses FastAPI over Node for this reason.  
**Consequence:** Frontend uses Bun/Vite, but backend remains Python.

## ADR-002 — Use Bun for all JS package/dev commands
**Decision:** All frontend JS commands use Bun; never npm.  
**Rationale:** User requirement and project brief.  
**Consequence:** Handoffs must reject `npm install`, `npm run`, and `package-lock.json`.

## ADR-003 — Separate batch pipeline from query path
**Decision:** Spatial joins and feature flags are precomputed in the pipeline, not during `/parcels` requests.  
**Rationale:** Parcel-scale spatial joins are too expensive for interactive filtering.  
**Consequence:** Backend query remains a simple PostGIS filter over enriched rows.

## ADR-004 — PostGIS schema starts NZ-first but global-ready
**Decision:** Include `country_code` and `data_source` in `parcels` from day one; Milestone 1 only targets NZ.  
**Rationale:** Brief explicitly requires NZ-only v1 with global-ready schema.  
**Consequence:** No global data work in M1.

## ADR-005 — PMTiles is future context layer, not M1 blocker
**Decision:** M1 does not generate PMTiles. It scaffolds app/API/pipeline and renders GeoJSON from `/parcels`.  
**Rationale:** First useful success condition prioritizes local API/map/pipeline verification.  
**Consequence:** Frontend should not block on R2/S3 or tippecanoe.

## ADR-006 — Local Docker Compose PostGIS before Supabase
**Decision:** M1 uses local PostGIS via Docker Compose; Supabase remains target managed PostGIS for later.  
**Rationale:** Local reproducibility first.  
**Consequence:** Deployment and Supabase migration are later architecture/devops packets.

## ADR-007 — Mocked/tiny GeoJSON is acceptable for M1 integration
**Decision:** `/parcels` may return mocked or tiny seeded GeoJSON while pipeline fixture work lands.  
**Rationale:** Allows frontend/backend integration without waiting for full data ingestion.  
**Consequence:** Must clearly mark mocked data and maintain the real PostGIS fixture verification path.

## Architect Validation Requested
- Confirm schema/index split between `db/schema.sql`, backend, and pipeline.
- Confirm asyncpg vs SQLAlchemy boundary for M1 backend.
- Confirm no-key basemap fallback strategy for local dev.
- Confirm whether pipeline fixture can be committed or should be generated during setup.
