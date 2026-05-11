# Kahu

**Slug:** kahu  
**Created:** 2026-05-11  
**Status:** build

## What
A web app for discovering rural New Zealand land parcels by filtering parcels on natural features, access, and size.

## Who for
Primary: someone looking for rural land to build an off-grid cabin. Secondary: energy prospectors and forestry/carbon investors evaluating land by terrain and feature criteria.

## Why now
The source datasets are open and spatially rich, but parcel discovery currently requires GIS tooling and domain knowledge. Kahu turns precomputed parcel feature flags into a local-searchable map tool before investing in a full listing, auth, or ownership product.

## Success
First useful success: a local app shows NZ map bounds, `/health` works, `/parcels` returns GeoJSON, and the pipeline can load one real sample dataset or documented fixture into PostGIS.

## Out of scope
- User auth/accounts
- Ownership lookup
- Saving/bookmarking parcels
- Real-time data updates
- Satellite ML classification / AlphaEarth
- Global ingestion beyond NZ
- Mobile app
- UI polish beyond the first map shell

## User Stories
1. As an off-grid land seeker, I can view rural NZ parcel candidates on a map, so that I can explore areas visually.
2. As an off-grid land seeker, I can filter parcels by river/lake/native bush/road access/area, so that I can narrow to relevant terrain.
3. As a developer, I can run PostGIS, FastAPI, and Vite locally, so that the app can be built and tested incrementally.
4. As a data pipeline developer, I can load a sample parcel dataset into PostGIS, so that spatial queries and indexes are verified before UI polish.

## Acceptance Criteria — Milestone 1
- [ ] Repository scaffold exists with `frontend/`, `backend/`, `pipeline/`, and root `docker-compose.yml`.
- [ ] All JS package/dev commands use Bun; no npm commands or npm lockfile are introduced.
- [ ] `docker-compose.yml` starts local PostGIS with the PostGIS extension enabled.
- [ ] Database schema includes the `parcels` table, geometry column, spatial index, and basic filter indexes.
- [ ] FastAPI exposes `GET /health` returning `{ "status": "ok" }`.
- [ ] FastAPI exposes `GET /parcels` stub returning a GeoJSON FeatureCollection, capped at 500 results, with bbox/filter query params accepted even if mocked initially.
- [ ] Frontend Vite/React shell renders a MapLibre map centered/bounded on New Zealand.
- [ ] Frontend fetches `/parcels` and displays mocked/tiny seeded GeoJSON on the map.
- [ ] `pipeline/ingest.py` is a real skeleton for downloading/loading LINZ cadastre or a documented fixture into PostGIS.
- [ ] Verification docs show PostGIS extension, spatial index creation, and one test spatial query passing.

## Open Questions
- Which basemap provider/key should be used for local development: MapTiler, Stadia, or a no-key demo style?
- Should Milestone 1 use a real LINZ sample download or a committed fixture if network/API access is unavailable?
- Who owns deployment choices later: Railway vs Fly.io and Vercel vs Netlify need architect validation before implementation.
