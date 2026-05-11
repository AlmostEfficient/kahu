CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS parcels (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_id TEXT NOT NULL UNIQUE,
  address TEXT,
  region TEXT,
  country_code CHAR(2) NOT NULL DEFAULT 'NZ',
  data_source TEXT NOT NULL DEFAULT 'fixture',
  area_ha NUMERIC(12, 4) NOT NULL CHECK (area_ha >= 0),
  has_river BOOLEAN NOT NULL DEFAULT FALSE,
  has_lake BOOLEAN NOT NULL DEFAULT FALSE,
  has_native_bush BOOLEAN NOT NULL DEFAULT FALSE,
  has_road_access BOOLEAN NOT NULL DEFAULT FALSE,
  geom geometry(MultiPolygon, 4326) NOT NULL,
  properties JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS parcels_geom_gix ON parcels USING GIST (geom);
CREATE INDEX IF NOT EXISTS parcels_region_idx ON parcels (region);
CREATE INDEX IF NOT EXISTS parcels_country_code_idx ON parcels (country_code);
CREATE INDEX IF NOT EXISTS parcels_area_ha_idx ON parcels (area_ha);
CREATE INDEX IF NOT EXISTS parcels_feature_flags_idx ON parcels (has_river, has_lake, has_native_bush, has_road_access);
CREATE INDEX IF NOT EXISTS parcels_data_source_idx ON parcels (data_source);

INSERT INTO parcels (
  source_id,
  address,
  region,
  country_code,
  data_source,
  area_ha,
  has_river,
  has_lake,
  has_native_bush,
  has_road_access,
  geom,
  properties
) VALUES
  (
    'fixture-wellington-001',
    'Fixture parcel near Wellington',
    'Wellington',
    'NZ',
    'fixture',
    12.5,
    TRUE,
    FALSE,
    TRUE,
    TRUE,
    ST_Multi(ST_GeomFromText('POLYGON((174.70 -41.32,174.72 -41.32,174.72 -41.30,174.70 -41.30,174.70 -41.32))', 4326)),
    '{"mocked": true, "notes": "Tiny seeded M1 parcel"}'::jsonb
  ),
  (
    'fixture-canterbury-001',
    'Fixture parcel near Canterbury',
    'Canterbury',
    'NZ',
    'fixture',
    48.75,
    FALSE,
    FALSE,
    FALSE,
    TRUE,
    ST_Multi(ST_GeomFromText('POLYGON((172.55 -43.58,172.59 -43.58,172.59 -43.54,172.55 -43.54,172.55 -43.58))', 4326)),
    '{"mocked": true, "notes": "Tiny seeded M1 parcel"}'::jsonb
  )
ON CONFLICT (source_id) DO NOTHING;
