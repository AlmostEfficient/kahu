// ---------------------------------------------------------------------------
// Types matching the backend API contract.
// ---------------------------------------------------------------------------

/** A single GeoJSON Feature representing a parcel. */
export interface ParcelFeatureProperties {
  id: string;
  source_id: string;
  country_code: string;
  region: string | null;
  data_source: string;
  area_ha: number;
  has_river: boolean;
  has_lake: boolean;
  has_native_bush: boolean;
  has_road_access: boolean;
}

export interface ParcelFeature {
  type: "Feature";
  geometry: GeoJSON.Geometry;
  properties: ParcelFeatureProperties;
}

export interface ParcelFeatureCollection {
  type: "FeatureCollection";
  features: ParcelFeature[];
}

/** Query parameters sent to GET /parcels. */
export interface ParcelQuery {
  bbox: string; // "min_lng,min_lat,max_lng,max_lat"
  has_river?: boolean;
  has_lake?: boolean;
  has_native_bush?: boolean;
  has_road_access?: boolean;
  min_ha?: number;
  max_ha?: number;
  region?: string;
}

/** Response from GET /health. */
export interface HealthResponse {
  status: string;
}

// ---------------------------------------------------------------------------
// NZ bounding box — used as default viewport and initial query bounds.
// ---------------------------------------------------------------------------

/** Approximate bounding box of mainland New Zealand. */
export const NZ_BBOX = {
  min_lng: 166.0,
  min_lat: -47.5,
  max_lng: 179.0,
  max_lat: -34.0,
} as const;

export function nzBboxString(): string {
  return `${NZ_BBOX.min_lng},${NZ_BBOX.min_lat},${NZ_BBOX.max_lng},${NZ_BBOX.max_lat}`;
}
