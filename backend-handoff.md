# Kahu backend handoff

Updated: 2026-05-11T07:57:28Z
Task: t_a462676c

## Shipped

- Local PostGIS compose service in `docker-compose.yml`.
- Forward-only init SQL in `db/init/001_parcels.sql`:
  - enables `postgis`
  - creates `parcels`
  - adds GIST geometry index `parcels_geom_gix`
  - adds filter indexes for region, country, area, feature flags, and data source
  - seeds two tiny M1 fixture parcels
- Verification commands in `db/README.md` for:
  - PostGIS extension
  - spatial index
  - bbox `ST_Intersects` query
- FastAPI backend in `backend/app`:
  - `GET /health` returns `{ "status": "ok" }`
  - `GET /parcels` accepts `bbox`, `has_river`, `has_lake`, `has_native_bush`, `has_road_access`, `min_ha`, `max_ha`, and `region`
  - response is a valid GeoJSON FeatureCollection capped at 500
  - uses PostGIS when `DATABASE_URL` is set and falls back to tiny mocked fixtures otherwise
- Backend tests in `backend/tests/test_api.py`.

## Commands run

```sh
cd /opt/data/workspace/projects/kahu/backend
python3 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
python -m pytest
python -m compileall app
```

Results:

- `python -m pytest`: 3 passed
- `python -m compileall app`: passed

## Blockers / caveats

- Docker compose verification could not be run in this worker environment because `docker compose` is not installed (`docker: 'compose' is not a docker command`). The compose file and SQL are present for local verification where the Compose plugin is available.

## Environment

Optional for DB-backed parcel queries:

```sh
DATABASE_URL=postgresql://kahu:kahu_dev_password@localhost:5432/kahu
```
