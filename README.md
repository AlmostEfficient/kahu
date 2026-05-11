# Kahu

Milestone 1 local skeleton for a PostGIS + FastAPI + map workflow.

## Local PostGIS

```sh
docker compose up -d postgis
```

PostGIS schema and fixture seed live in `db/init/001_parcels.sql`. Verification commands are documented in `db/README.md`.

## Backend

```sh
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

Optional PostGIS-backed queries:

```sh
export DATABASE_URL='postgresql://kahu:kahu_dev_password@localhost:5432/kahu'
uvicorn app.main:app --reload
```

Smoke checks:

```sh
curl http://localhost:8000/health
curl 'http://localhost:8000/parcels?bbox=174.6,-41.4,174.8,-41.2'
```

## JS commands

Use Bun only for frontend work. Do not use npm or create `package-lock.json`.
