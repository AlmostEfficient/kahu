#!/usr/bin/env python3
"""
Kahu M1 data ingestion skeleton.

Milestone 1 intentionally loads a tiny documented fixture instead of attempting
full New Zealand imports. The structure below keeps the future LINZ/LCDB/topo
pipeline explicit while providing a runnable PostGIS fixture path today.

Default connection:
  postgresql://kahu:kahu@localhost:5432/kahu
Override with DATABASE_URL.

Examples:
  python pipeline/ingest.py fixture-load
  python pipeline/ingest.py verify
  python pipeline/ingest.py print-fixture-sql
  python pipeline/ingest.py linz-download --explain
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

DEFAULT_DATABASE_URL = "postgresql://kahu:kahu@localhost:5432/kahu"
FIXTURE_PATH = Path(__file__).with_name("fixtures").joinpath("sample_parcels.geojson")


PARCELS_SCHEMA_SQL = """
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS parcels (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id TEXT NOT NULL UNIQUE,
    address TEXT,
    country_code CHAR(2) NOT NULL DEFAULT 'NZ',
    region TEXT,
    data_source TEXT NOT NULL,
    area_ha NUMERIC(12, 4) NOT NULL CHECK (area_ha >= 0),
    has_river BOOLEAN NOT NULL DEFAULT false,
    has_lake BOOLEAN NOT NULL DEFAULT false,
    has_native_bush BOOLEAN NOT NULL DEFAULT false,
    has_road_access BOOLEAN NOT NULL DEFAULT false,
    geom geometry(MultiPolygon, 4326) NOT NULL,
    properties JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS parcels_geom_gix ON parcels USING GIST (geom);
CREATE INDEX IF NOT EXISTS parcels_region_idx ON parcels (region);
CREATE INDEX IF NOT EXISTS parcels_country_code_idx ON parcels (country_code);
CREATE INDEX IF NOT EXISTS parcels_area_ha_idx ON parcels (area_ha);
CREATE INDEX IF NOT EXISTS parcels_feature_flags_idx
    ON parcels (has_river, has_lake, has_native_bush, has_road_access);
CREATE INDEX IF NOT EXISTS parcels_data_source_idx ON parcels (data_source);
""".strip()


UPSERT_PARCEL_SQL = """
INSERT INTO parcels (
    source_id,
    address,
    country_code,
    region,
    data_source,
    area_ha,
    has_river,
    has_lake,
    has_native_bush,
    has_road_access,
    geom,
    properties,
    updated_at
)
VALUES (
    %(source_id)s,
    %(address)s,
    %(country_code)s,
    %(region)s,
    %(data_source)s,
    %(area_ha)s,
    %(has_river)s,
    %(has_lake)s,
    %(has_native_bush)s,
    %(has_road_access)s,
    ST_Multi(ST_SetSRID(ST_GeomFromGeoJSON(%(geometry_json)s), 4326)),
    %(properties_json)s::jsonb,
    now()
)
ON CONFLICT (source_id) DO UPDATE SET
    address = EXCLUDED.address,
    country_code = EXCLUDED.country_code,
    region = EXCLUDED.region,
    data_source = EXCLUDED.data_source,
    area_ha = EXCLUDED.area_ha,
    has_river = EXCLUDED.has_river,
    has_lake = EXCLUDED.has_lake,
    has_native_bush = EXCLUDED.has_native_bush,
    has_road_access = EXCLUDED.has_road_access,
    geom = EXCLUDED.geom,
    properties = EXCLUDED.properties,
    updated_at = now();
""".strip()


VERIFY_SQL = """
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
""".strip()


@dataclass(frozen=True)
class ParcelFixture:
    id: str
    source_id: str | None
    address: str | None
    country_code: str
    region: str | None
    data_source: str
    area_ha: float
    has_river: bool
    has_lake: bool
    has_native_bush: bool
    has_road_access: bool
    geometry_json: str


class PipelineError(RuntimeError):
    pass


def connect(database_url: str):
    """Connect using psycopg v3 if installed, otherwise psycopg2."""
    try:
        import psycopg  # type: ignore

        return psycopg.connect(database_url)
    except ModuleNotFoundError:
        try:
            import psycopg2  # type: ignore
        except ModuleNotFoundError as exc:
            raise PipelineError(
                "Missing Postgres driver. Install one with: pip install psycopg[binary] "
                "or pip install psycopg2-binary"
            ) from exc
        return psycopg2.connect(database_url)


def load_fixture(path: Path = FIXTURE_PATH) -> list[ParcelFixture]:
    if not path.exists():
        raise PipelineError(f"Fixture file not found: {path}")

    data = json.loads(path.read_text())
    if data.get("type") != "FeatureCollection":
        raise PipelineError("Fixture must be a GeoJSON FeatureCollection")

    fixtures: list[ParcelFixture] = []
    for feature in data.get("features", []):
        properties = feature.get("properties", {})
        geometry = feature.get("geometry")
        if not geometry:
            raise PipelineError("Every fixture feature must include geometry")
        fixtures.append(
            ParcelFixture(
                id=require_str(properties, "id"),
                source_id=properties.get("source_id"),
                address=properties.get("address"),
                country_code=properties.get("country_code", "NZ"),
                region=properties.get("region"),
                data_source=properties.get("data_source", "kahu-fixture"),
                area_ha=float(properties.get("area_ha", 0)),
                has_river=bool(properties.get("has_river", False)),
                has_lake=bool(properties.get("has_lake", False)),
                has_native_bush=bool(properties.get("has_native_bush", False)),
                has_road_access=bool(properties.get("has_road_access", False)),
                geometry_json=json.dumps(geometry),
            )
        )
    if not fixtures:
        raise PipelineError("Fixture file contains no parcel features")
    return fixtures


def require_str(properties: dict[str, Any], key: str) -> str:
    value = properties.get(key)
    if not isinstance(value, str) or not value:
        raise PipelineError(f"Fixture property {key!r} must be a non-empty string")
    return value


def as_record(fixture: ParcelFixture) -> dict[str, Any]:
    return {
        "id": fixture.id,
        "source_id": fixture.source_id,
        "address": fixture.address,
        "country_code": fixture.country_code,
        "region": fixture.region,
        "data_source": fixture.data_source,
        "area_ha": fixture.area_ha,
        "has_river": fixture.has_river,
        "has_lake": fixture.has_lake,
        "has_native_bush": fixture.has_native_bush,
        "has_road_access": fixture.has_road_access,
        "geometry_json": fixture.geometry_json,
        "properties_json": json.dumps({"fixture_id": fixture.id, "mocked": True}),
    }


def initialize_schema(conn: Any) -> None:
    with conn.cursor() as cur:
        cur.execute(PARCELS_SCHEMA_SQL)
    conn.commit()


def insert_fixtures(conn: Any, fixtures: Iterable[ParcelFixture]) -> int:
    count = 0
    with conn.cursor() as cur:
        for fixture in fixtures:
            cur.execute(UPSERT_PARCEL_SQL, as_record(fixture))
            count += 1
    conn.commit()
    return count


def verify_fixture(conn: Any) -> list[dict[str, Any]]:
    with conn.cursor() as cur:
        cur.execute(VERIFY_SQL)
        columns = [desc[0] for desc in cur.description]
        rows = cur.fetchall()
    return [dict(zip(columns, row)) for row in rows]


def fixture_load(args: argparse.Namespace) -> int:
    fixtures = load_fixture(Path(args.fixture))
    database_url = args.database_url or os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)
    with connect(database_url) as conn:
        if not args.skip_schema:
            initialize_schema(conn)
        count = insert_fixtures(conn, fixtures)
    print(f"Loaded {count} fixture parcel(s) into PostGIS parcels table.")
    return 0


def verify(args: argparse.Namespace) -> int:
    database_url = args.database_url or os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)
    with connect(database_url) as conn:
        rows = verify_fixture(conn)
    print(json.dumps(rows, indent=2, default=str))
    if not rows or not rows[0].get("intersects_wellington_bbox"):
        raise PipelineError("Spatial query did not find fixture parcel in Wellington bbox")
    return 0


def print_fixture_sql(_: argparse.Namespace) -> int:
    print("-- Schema bootstrap")
    print(PARCELS_SCHEMA_SQL)
    print("\n-- Verification spatial query")
    print(VERIFY_SQL + ";")
    return 0


def linz_download(args: argparse.Namespace) -> int:
    message = {
        "status": "placeholder",
        "reason": "M1 does not attempt a full LINZ import or require a LINZ API key.",
        "future_sources": {
            "linz_cadastre_parcels": "LINZ Data Service cadastral parcel polygons; requires LDS API key for automated download.",
            "lcdb_land_cover": "LCDB classes for native bush/enrichment flags.",
            "topo_rivers_lakes_roads": "LINZ topo hydro/transport layers for has_river, has_lake, has_road_access flags.",
        },
        "future_steps": [
            "Download bounded AOI extracts rather than full NZ for development.",
            "Normalize source geometries to EPSG:4326 MultiPolygon parcel rows.",
            "Precompute feature booleans via spatial joins outside the request path.",
            "Upsert into parcels using stable source IDs and country_code='NZ'.",
        ],
    }
    if args.explain:
        print(json.dumps(message, indent=2))
        return 0
    raise PipelineError("LINZ download/load is a documented placeholder in M1. Use --explain or fixture-load.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Kahu parcel ingestion pipeline")
    parser.add_argument("--database-url", help="PostGIS connection URL; defaults to DATABASE_URL or local kahu compose URL")
    subparsers = parser.add_subparsers(dest="command", required=True)

    fixture_parser = subparsers.add_parser("fixture-load", help="Load committed sample parcel fixture into PostGIS")
    fixture_parser.add_argument("--fixture", default=str(FIXTURE_PATH), help="Path to GeoJSON fixture")
    fixture_parser.add_argument("--skip-schema", action="store_true", help="Do not create parcels table/indexes before load")
    fixture_parser.set_defaults(func=fixture_load)

    verify_parser = subparsers.add_parser("verify", help="Run spatial query against loaded fixture parcel")
    verify_parser.set_defaults(func=verify)

    sql_parser = subparsers.add_parser("print-fixture-sql", help="Print schema and verification SQL for manual psql use")
    sql_parser.set_defaults(func=print_fixture_sql)

    linz_parser = subparsers.add_parser("linz-download", help="Future LINZ cadastre download/load placeholder")
    linz_parser.add_argument("--explain", action="store_true", help="Print planned sources/steps instead of failing")
    linz_parser.set_defaults(func=linz_download)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except PipelineError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
