# Kahu local PostGIS verification

Start local PostGIS:

```sh
docker compose up -d postgis
```

Check the PostGIS extension:

```sh
docker compose exec postgis psql -U kahu -d kahu -c "SELECT extname, extversion FROM pg_extension WHERE extname = 'postgis';"
```

Check that the spatial index exists:

```sh
docker compose exec postgis psql -U kahu -d kahu -c "SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'parcels' AND indexname = 'parcels_geom_gix';"
```

Run one spatial bbox query:

```sh
docker compose exec postgis psql -U kahu -d kahu -c "SELECT source_id, region, area_ha FROM parcels WHERE geom && ST_MakeEnvelope(174.6, -41.4, 174.8, -41.2, 4326) AND ST_Intersects(geom, ST_MakeEnvelope(174.6, -41.4, 174.8, -41.2, 4326));"
```

Expected M1 result: at least `fixture-wellington-001` is returned after init SQL runs.
