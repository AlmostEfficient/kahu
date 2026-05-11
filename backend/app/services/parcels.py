import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ParcelFilters:
    bbox: tuple[float, float, float, float] | None = None
    has_river: bool | None = None
    has_lake: bool | None = None
    has_native_bush: bool | None = None
    has_road_access: bool | None = None
    min_ha: float | None = None
    max_ha: float | None = None
    region: str | None = None


MOCK_FEATURES: list[dict[str, Any]] = [
    {
        "type": "Feature",
        "id": "fixture-wellington-001",
        "properties": {
            "source_id": "fixture-wellington-001",
            "address": "Fixture parcel near Wellington",
            "region": "Wellington",
            "country_code": "NZ",
            "data_source": "mock-fixture",
            "area_ha": 12.5,
            "has_river": True,
            "has_lake": False,
            "has_native_bush": True,
            "has_road_access": True,
            "mocked": True,
        },
        "geometry": {
            "type": "MultiPolygon",
            "coordinates": [[[[174.70, -41.32], [174.72, -41.32], [174.72, -41.30], [174.70, -41.30], [174.70, -41.32]]]],
        },
    },
    {
        "type": "Feature",
        "id": "fixture-canterbury-001",
        "properties": {
            "source_id": "fixture-canterbury-001",
            "address": "Fixture parcel near Canterbury",
            "region": "Canterbury",
            "country_code": "NZ",
            "data_source": "mock-fixture",
            "area_ha": 48.75,
            "has_river": False,
            "has_lake": False,
            "has_native_bush": False,
            "has_road_access": True,
            "mocked": True,
        },
        "geometry": {
            "type": "MultiPolygon",
            "coordinates": [[[[172.55, -43.58], [172.59, -43.58], [172.59, -43.54], [172.55, -43.54], [172.55, -43.58]]]],
        },
    },
]


def _feature_bbox(feature: dict[str, Any]) -> tuple[float, float, float, float]:
    coords = feature["geometry"]["coordinates"][0][0]
    lngs = [point[0] for point in coords]
    lats = [point[1] for point in coords]
    return min(lngs), min(lats), max(lngs), max(lats)


def _intersects(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    return a[0] <= b[2] and a[2] >= b[0] and a[1] <= b[3] and a[3] >= b[1]


def _matches_filters(feature: dict[str, Any], filters: ParcelFilters) -> bool:
    props = feature["properties"]
    if filters.bbox is not None and not _intersects(_feature_bbox(feature), filters.bbox):
        return False
    for flag in ("has_river", "has_lake", "has_native_bush", "has_road_access"):
        expected = getattr(filters, flag)
        if expected is not None and props[flag] is not expected:
            return False
    if filters.min_ha is not None and props["area_ha"] < filters.min_ha:
        return False
    if filters.max_ha is not None and props["area_ha"] > filters.max_ha:
        return False
    if filters.region is not None and props["region"].lower() != filters.region.lower():
        return False
    return True


async def list_parcels_geojson(pool: Any, filters: ParcelFilters, limit: int = 500) -> dict[str, Any]:
    if pool is not None:
        rows = await _query_postgis(pool, filters, limit)
        if rows:
            return {"type": "FeatureCollection", "features": rows}

    features = [feature for feature in MOCK_FEATURES if _matches_filters(feature, filters)][:limit]
    return {"type": "FeatureCollection", "features": features}


async def _query_postgis(pool: Any, filters: ParcelFilters, limit: int) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []

    if filters.bbox is not None:
        clauses.extend(
            [
                "geom && ST_MakeEnvelope($1, $2, $3, $4, 4326)",
                "ST_Intersects(geom, ST_MakeEnvelope($1, $2, $3, $4, 4326))",
            ]
        )
        params.extend(filters.bbox)

    for field in ("has_river", "has_lake", "has_native_bush", "has_road_access"):
        value = getattr(filters, field)
        if value is not None:
            params.append(value)
            clauses.append(f"{field} = ${len(params)}")
    if filters.min_ha is not None:
        params.append(filters.min_ha)
        clauses.append(f"area_ha >= ${len(params)}")
    if filters.max_ha is not None:
        params.append(filters.max_ha)
        clauses.append(f"area_ha <= ${len(params)}")
    if filters.region is not None:
        params.append(filters.region)
        clauses.append(f"region = ${len(params)}")

    params.append(limit)
    sql = f"""
        SELECT
          source_id,
          address,
          region,
          country_code,
          data_source,
          area_ha::float AS area_ha,
          has_river,
          has_lake,
          has_native_bush,
          has_road_access,
          properties,
          ST_AsGeoJSON(geom)::json AS geometry
        FROM parcels
        {"WHERE " + " AND ".join(clauses) if clauses else ""}
        ORDER BY source_id
        LIMIT ${len(params)}
    """
    async with pool.acquire() as conn:
        records = await conn.fetch(sql, *params)

    features: list[dict[str, Any]] = []
    for row in records:
        properties = dict(row["properties"] or {})
        properties.update(
            {
                "source_id": row["source_id"],
                "address": row["address"],
                "region": row["region"],
                "country_code": row["country_code"],
                "data_source": row["data_source"],
                "area_ha": row["area_ha"],
                "has_river": row["has_river"],
                "has_lake": row["has_lake"],
                "has_native_bush": row["has_native_bush"],
                "has_road_access": row["has_road_access"],
            }
        )
        geometry = row["geometry"]
        if isinstance(geometry, str):
            geometry = json.loads(geometry)
        features.append({"type": "Feature", "id": row["source_id"], "properties": properties, "geometry": geometry})
    return features
