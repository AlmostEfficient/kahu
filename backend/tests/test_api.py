from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_ok() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_parcels_returns_geojson_feature_collection() -> None:
    with TestClient(app) as client:
        response = client.get("/parcels", params={"bbox": "174.6,-41.4,174.8,-41.2"})

    assert response.status_code == 200
    body = response.json()
    assert body["type"] == "FeatureCollection"
    assert len(body["features"]) == 1
    assert body["features"][0]["type"] == "Feature"
    assert body["features"][0]["geometry"]["type"] == "MultiPolygon"


def test_parcels_without_bbox_returns_capped_geojson_feature_collection() -> None:
    with TestClient(app) as client:
        response = client.get("/parcels")

    assert response.status_code == 200
    body = response.json()
    assert body["type"] == "FeatureCollection"
    assert len(body["features"]) <= 500
    assert body["features"][0]["type"] == "Feature"


def test_parcels_rejects_invalid_bbox_when_provided() -> None:
    with TestClient(app) as client:
        response = client.get("/parcels", params={"bbox": "174.6,-41.4,174.8"})

    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "INVALID_BBOX"


def test_parcels_accepts_planned_filters() -> None:
    with TestClient(app) as client:
        response = client.get(
            "/parcels",
            params={
                "bbox": "160,-50,180,-30",
                "has_river": "true",
                "has_lake": "false",
                "has_native_bush": "true",
                "has_road_access": "true",
                "min_ha": "1",
                "max_ha": "20",
                "region": "Wellington",
            },
        )

    assert response.status_code == 200
    body = response.json()
    assert len(body["features"]) == 1
    assert body["features"][0]["properties"]["region"] == "Wellington"
