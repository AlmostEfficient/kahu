# Kahu Pipeline

Milestone 1 uses a committed, documented fixture parcel to verify the PostGIS load path and spatial query shape without requiring a LINZ API key or a full New Zealand import.

## Fixture load

Prerequisites:
- Local PostGIS running and reachable via `DATABASE_URL`, or the default `postgresql://kahu:kahu@localhost:5432/kahu`.
- A Python Postgres driver: `psycopg[binary]` or `psycopg2-binary`.

Commands:

```bash
python pipeline/ingest.py fixture-load
python pipeline/ingest.py verify
```

The loader creates the M1-compatible `parcels` table when missing, enables `postgis`, creates a GIST spatial index, and upserts the sample parcel from `pipeline/fixtures/sample_parcels.geojson`.

The verification command runs this spatial query against the loaded fixture:

```sql
SELECT
    id,
    region,
    ROUND(area_ha::numeric, 2) AS area_ha,
    ST_Intersects(
        geom,
        ST_SetSRID(ST_MakeEnvelope(174.70, -41.35, 174.90, -41.15), 4326)
    ) AS intersects_wellington_bbox,
    ST_AsGeoJSON(ST_Envelope(geom)) AS envelope_geojson
FROM parcels
WHERE source_id = 'fixture-linz-parcel-001';
```

Expected result: one row with `intersects_wellington_bbox = true`.

If a database is not available, print the schema and verification SQL for manual review:

```bash
python pipeline/ingest.py print-fixture-sql
```

## Future real-data path

The CLI includes a placeholder for the future LINZ cadastre load:

```bash
python pipeline/ingest.py linz-download --explain
```

Planned sources:
- LINZ Data Service cadastral parcel polygons for parcel geometry. Automated download will require a LINZ Data Service API key supplied via env, not committed.
- LCDB land-cover classes for `has_native_bush` and other vegetation enrichment.
- LINZ topo rivers, lakes, and roads layers for `has_river`, `has_lake`, and `has_road_access` enrichment.

M1 deliberately does not attempt a full NZ import. Future imports should use bounded AOI extracts during development, normalize to EPSG:4326 `MultiPolygon`, precompute feature booleans outside the API request path, then upsert rows by stable source ID.
