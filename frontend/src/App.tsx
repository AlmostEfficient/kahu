// ---------------------------------------------------------------------------
// App shell — dark two-panel layout (sidebar + map).
// On mount, fetches parcels for the default NZ bbox. Refetches when filters
// change (debounced) or when the map viewport changes.
// ---------------------------------------------------------------------------

import "maplibre-gl/dist/maplibre-gl.css";
import { useCallback, useEffect, useRef, useState } from "react";
import { fetchParcels } from "./api/parcels";
import MapView from "./components/MapView";
import Sidebar from "./components/Sidebar";
import type { FilterState } from "./components/Sidebar";
import type { ParcelFeatureCollection } from "./types";
import { nzBboxString } from "./types";

const INITIAL_FILTERS: FilterState = {
  has_river: null,
  has_lake: null,
  has_native_bush: null,
  has_road_access: null,
  min_ha: "",
  max_ha: "",
  region: "",
};

/** Debounce a value by N milliseconds. */
function useDebounce<T>(value: T, delay: number): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const id = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(id);
  }, [value, delay]);
  return debounced;
}

export default function App() {
  const [filters, setFilters] = useState<FilterState>(INITIAL_FILTERS);
  const [parcels, setParcels] = useState<ParcelFeatureCollection | null>(
    null
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const debouncedFilters = useDebounce(filters, 300);
  const prevFiltersRef = useRef<FilterState | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  // -----------------------------------------------------------------------
  // Fetch parcels when debounced filters change.
  // -----------------------------------------------------------------------
  const loadParcels = useCallback(async (f: FilterState) => {
    // Cancel any in-flight request
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;

    setLoading(true);
    setError(null);

    try {
      const result = await fetchParcels({
        bbox: nzBboxString(),
        has_river: f.has_river ?? undefined,
        has_lake: f.has_lake ?? undefined,
        has_native_bush: f.has_native_bush ?? undefined,
        has_road_access: f.has_road_access ?? undefined,
        min_ha: f.min_ha ? Number(f.min_ha) : undefined,
        max_ha: f.max_ha ? Number(f.max_ha) : undefined,
        region: f.region || undefined,
      });
      if (!controller.signal.aborted) {
        setParcels(result);
      }
    } catch (err: unknown) {
      if (
        err instanceof DOMException &&
        err.name === "AbortError"
      ) {
        return; // stale request, ignore
      }
      if (!controller.signal.aborted) {
        setError(
          err instanceof Error ? err.message : "Failed to load parcels"
        );
        setParcels(null);
      }
    } finally {
      if (!controller.signal.aborted) {
        setLoading(false);
      }
    }
  }, []);

  // Initial fetch + refetch on filter change
  useEffect(() => {
    if (debouncedFilters !== prevFiltersRef.current) {
      prevFiltersRef.current = debouncedFilters;
      loadParcels(debouncedFilters);
    }
  }, [debouncedFilters, loadParcels]);

  // -----------------------------------------------------------------------
  // Render
  // -----------------------------------------------------------------------
  return (
    <div className="flex h-screen w-screen overflow-hidden bg-gray-950">
      <Sidebar
        filters={filters}
        onChange={setFilters}
        parcelCount={parcels?.features.length ?? 0}
      />

      <div className="flex flex-1 flex-col">
        {/* Error banner */}
        {error && (
          <div className="flex items-center gap-2 bg-red-900/50 px-4 py-1.5 text-xs text-red-200">
            <span className="font-medium">Error:</span> {error}
            <button
              type="button"
              onClick={() => loadParcels(debouncedFilters)}
              className="ml-auto rounded bg-red-800 px-2 py-0.5 text-xs hover:bg-red-700"
            >
              Retry
            </button>
          </div>
        )}

        <MapView parcels={parcels} loading={loading} />
      </div>
    </div>
  );
}
