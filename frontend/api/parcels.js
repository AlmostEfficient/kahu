const MOCK_FEATURES = [
  {
    type: "Feature",
    id: "fixture-wellington-001",
    properties: {
      source_id: "fixture-wellington-001",
      address: "Fixture parcel near Wellington",
      region: "Wellington",
      country_code: "NZ",
      data_source: "mock-fixture",
      area_ha: 12.5,
      has_river: true,
      has_lake: false,
      has_native_bush: true,
      has_road_access: true,
      mocked: true,
    },
    geometry: {
      type: "MultiPolygon",
      coordinates: [[[[174.70, -41.32], [174.72, -41.32], [174.72, -41.30], [174.70, -41.30], [174.70, -41.32]]]],
    },
  },
  {
    type: "Feature",
    id: "fixture-canterbury-001",
    properties: {
      source_id: "fixture-canterbury-001",
      address: "Fixture parcel near Canterbury",
      region: "Canterbury",
      country_code: "NZ",
      data_source: "mock-fixture",
      area_ha: 48.75,
      has_river: false,
      has_lake: false,
      has_native_bush: false,
      has_road_access: true,
      mocked: true,
    },
    geometry: {
      type: "MultiPolygon",
      coordinates: [[[[172.55, -43.58], [172.59, -43.58], [172.59, -43.54], [172.55, -43.54], [172.55, -43.58]]]],
    },
  },
];

function parseBool(value) {
  if (value === undefined) return undefined;
  if (value === "true") return true;
  if (value === "false") return false;
  return undefined;
}

function featureBBox(feature) {
  const coords = feature.geometry.coordinates[0][0];
  const lngs = coords.map((point) => point[0]);
  const lats = coords.map((point) => point[1]);
  return [Math.min(...lngs), Math.min(...lats), Math.max(...lngs), Math.max(...lats)];
}

function intersects(a, b) {
  return a[0] <= b[2] && a[2] >= b[0] && a[1] <= b[3] && a[3] >= b[1];
}

function parseBBox(raw) {
  if (raw === undefined) return undefined;
  const parts = String(raw).split(",");
  if (parts.length !== 4) throw new Error("bbox must have four comma-separated numbers");
  const values = parts.map((part) => Number(part));
  if (values.some((value) => Number.isNaN(value))) throw new Error("bbox values must be numbers");
  const [minLng, minLat, maxLng, maxLat] = values;
  if (minLng < -180 || maxLng > 180 || minLat < -90 || maxLat > 90 || maxLng <= minLng || maxLat <= minLat) {
    throw new Error("bbox is outside valid bounds or has invalid min/max ordering");
  }
  return values;
}

function matches(feature, filters) {
  const props = feature.properties;
  if (filters.bbox !== undefined && !intersects(featureBBox(feature), filters.bbox)) return false;
  for (const flag of ["has_river", "has_lake", "has_native_bush", "has_road_access"]) {
    if (filters[flag] !== undefined && props[flag] !== filters[flag]) return false;
  }
  if (filters.min_ha !== undefined && props.area_ha < filters.min_ha) return false;
  if (filters.max_ha !== undefined && props.area_ha > filters.max_ha) return false;
  if (filters.region !== undefined && props.region.toLowerCase() !== String(filters.region).toLowerCase()) return false;
  return true;
}

export default function handler(req, res) {
  try {
    const { query } = req;
    const filters = {
      bbox: parseBBox(query.bbox),
      has_river: parseBool(query.has_river),
      has_lake: parseBool(query.has_lake),
      has_native_bush: parseBool(query.has_native_bush),
      has_road_access: parseBool(query.has_road_access),
      min_ha: query.min_ha === undefined ? undefined : Number(query.min_ha),
      max_ha: query.max_ha === undefined ? undefined : Number(query.max_ha),
      region: query.region,
    };

    if (Number.isNaN(filters.min_ha) || Number.isNaN(filters.max_ha)) {
      throw new Error("area filters must be numbers");
    }

    const features = MOCK_FEATURES.filter((feature) => matches(feature, filters)).slice(0, 500);
    res.status(200).json({ type: "FeatureCollection", features });
  } catch (error) {
    res.status(422).json({ detail: { code: "INVALID_QUERY", message: error.message } });
  }
}
