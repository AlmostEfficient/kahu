from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field, ValidationError, ValidationInfo, field_validator

from ..services.parcels import ParcelFilters, list_parcels_geojson

router = APIRouter()


class BBox(BaseModel):
    min_lng: float = Field(ge=-180, le=180)
    min_lat: float = Field(ge=-90, le=90)
    max_lng: float = Field(ge=-180, le=180)
    max_lat: float = Field(ge=-90, le=90)

    @field_validator("max_lng")
    @classmethod
    def max_lng_gt_min_lng(cls, value: float, info: ValidationInfo) -> float:
        min_lng = info.data.get("min_lng")
        if min_lng is not None and value <= min_lng:
            raise ValueError("max_lng must be greater than min_lng")
        return value

    @field_validator("max_lat")
    @classmethod
    def max_lat_gt_min_lat(cls, value: float, info: ValidationInfo) -> float:
        min_lat = info.data.get("min_lat")
        if min_lat is not None and value <= min_lat:
            raise ValueError("max_lat must be greater than min_lat")
        return value


class ParcelQuery(BaseModel):
    bbox: BBox | None = None
    has_river: bool | None = None
    has_lake: bool | None = None
    has_native_bush: bool | None = None
    has_road_access: bool | None = None
    min_ha: float | None = Field(default=None, ge=0)
    max_ha: float | None = Field(default=None, ge=0)
    region: str | None = Field(default=None, min_length=1, max_length=120)

    @field_validator("max_ha")
    @classmethod
    def max_ha_gte_min_ha(cls, value: float | None, info: ValidationInfo) -> float | None:
        min_ha = info.data.get("min_ha")
        if value is not None and min_ha is not None and value < min_ha:
            raise ValueError("max_ha must be greater than or equal to min_ha")
        return value


def parse_parcel_query(
    bbox: Annotated[
        str | None,
        Query(
            description="Bounding box as min_lng,min_lat,max_lng,max_lat",
            examples=["174.6,-41.4,174.8,-41.2"],
        ),
    ] = None,
    has_river: bool | None = None,
    has_lake: bool | None = None,
    has_native_bush: bool | None = None,
    has_road_access: bool | None = None,
    min_ha: float | None = Query(default=None, ge=0),
    max_ha: float | None = Query(default=None, ge=0),
    region: str | None = Query(default=None, min_length=1, max_length=120),
) -> ParcelQuery:
    parsed_bbox: BBox | None = None
    if bbox is not None:
        parts = bbox.split(",")
        if len(parts) != 4:
            raise HTTPException(
                status_code=422,
                detail={"code": "INVALID_BBOX", "message": "bbox must have four comma-separated numbers"},
            )
        try:
            min_lng, min_lat, max_lng, max_lat = [float(part) for part in parts]
        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail={"code": "INVALID_BBOX", "message": "bbox values must be numbers"},
            ) from exc
        parsed_bbox = BBox(min_lng=min_lng, min_lat=min_lat, max_lng=max_lng, max_lat=max_lat)
    try:
        return ParcelQuery(
            bbox=parsed_bbox,
            has_river=has_river,
            has_lake=has_lake,
            has_native_bush=has_native_bush,
            has_road_access=has_road_access,
            min_ha=min_ha,
            max_ha=max_ha,
            region=region,
        )
    except ValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail={"code": "INVALID_QUERY", "message": "Invalid parcel query", "details": exc.errors()},
        ) from exc


@router.get("/parcels")
async def parcels(request: Request, query: Annotated[ParcelQuery, Depends(parse_parcel_query)]) -> dict:
    bbox = None
    if query.bbox is not None:
        bbox = (query.bbox.min_lng, query.bbox.min_lat, query.bbox.max_lng, query.bbox.max_lat)
    filters = ParcelFilters(
        bbox=bbox,
        has_river=query.has_river,
        has_lake=query.has_lake,
        has_native_bush=query.has_native_bush,
        has_road_access=query.has_road_access,
        min_ha=query.min_ha,
        max_ha=query.max_ha,
        region=query.region,
    )
    return await list_parcels_geojson(getattr(request.app.state, "db_pool", None), filters, limit=500)
