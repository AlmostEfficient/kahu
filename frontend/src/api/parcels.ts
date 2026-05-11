// ---------------------------------------------------------------------------
// Typed API client for Kahu backend. No raw fetch in components.
// ---------------------------------------------------------------------------

import type {
  HealthResponse,
  ParcelFeatureCollection,
  ParcelQuery,
} from "../types";

const BASE = ""; // proxied via Vite

/** Build URL search params from a ParcelQuery object, skipping undefined. */
function toSearchParams(q: ParcelQuery): URLSearchParams {
  const p = new URLSearchParams();
  p.set("bbox", q.bbox);
  if (q.has_river !== undefined) p.set("has_river", String(q.has_river));
  if (q.has_lake !== undefined) p.set("has_lake", String(q.has_lake));
  if (q.has_native_bush !== undefined)
    p.set("has_native_bush", String(q.has_native_bush));
  if (q.has_road_access !== undefined)
    p.set("has_road_access", String(q.has_road_access));
  if (q.min_ha !== undefined) p.set("min_ha", String(q.min_ha));
  if (q.max_ha !== undefined) p.set("max_ha", String(q.max_ha));
  if (q.region !== undefined) p.set("region", q.region);
  return p;
}

/** Fetch health check. */
export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch(`${BASE}/health`);
  if (!res.ok) throw new Error(`Health check failed: ${res.status}`);
  return res.json() as Promise<HealthResponse>;
}

/** Fetch parcels matching the given filters. */
export async function fetchParcels(
  query: ParcelQuery
): Promise<ParcelFeatureCollection> {
  const params = toSearchParams(query);
  const url = `${BASE}/parcels?${params.toString()}`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`/parcels returned ${res.status}`);
  return res.json() as Promise<ParcelFeatureCollection>;
}
