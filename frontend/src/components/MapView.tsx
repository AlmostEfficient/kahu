// ---------------------------------------------------------------------------
// MapLibre GL JS map component.
// Server component not possible — needs browser DOM for WebGL canvas.
// ---------------------------------------------------------------------------

import { useCallback, useEffect, useRef, useState } from "react";
import maplibregl from "maplibre-gl";
import type { ParcelFeatureCollection } from "../types";
import { NZ_BBOX } from "../types";

// ---------------------------------------------------------------------------
// No-key basemap fallback (OpenFreeMap — free, no API key required).
// Replace with MapTiler / Stadia / custom style URL once a provider is chosen.
// ---------------------------------------------------------------------------
const BASEMAP_STYLE =
  "https://tiles.openfreemap.org/styles/liberty";

interface MapViewProps {
  parcels: ParcelFeatureCollection | null;
  loading: boolean;
}

export default function MapView({ parcels, loading }: MapViewProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const sourceAdded = useRef(false);
  const [mapReady, setMapReady] = useState(false);

  // --- 1. Initialise map once ---
  useEffect(() => {
    if (mapRef.current || !containerRef.current) return;

    const map = new maplibregl.Map({
      container: containerRef.current,
      style: BASEMAP_STYLE,
      center: [172.5, -41.5],
      zoom: 5,
      minZoom: 4,
      maxZoom: 16,
      attributionControl: false,
    });

    map.fitBounds(
      [
        [NZ_BBOX.min_lng, NZ_BBOX.min_lat],
        [NZ_BBOX.max_lng, NZ_BBOX.max_lat],
      ],
      { padding: 40, animate: false }
    );

    // Add navigation + attribution controls
    map.addControl(new maplibregl.NavigationControl(), "top-right");
    map.addControl(new maplibregl.AttributionControl({ compact: true }), "bottom-right");

    map.on("load", () => {
      sourceAdded.current = false;
      setMapReady(true);
    });

    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
      sourceAdded.current = false;
    };
  }, []);

  // --- 2. Update parcels source/layer when data arrives ---
  const updateParcels = useCallback(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;

    // Remove stale source + layers
    if (sourceAdded.current) {
      if (map.getLayer("parcels-fill")) map.removeLayer("parcels-fill");
      if (map.getLayer("parcels-outline"))
        map.removeLayer("parcels-outline");
      if (map.getSource("parcels")) map.removeSource("parcels");
    }

    if (!parcels || parcels.features.length === 0) {
      sourceAdded.current = false;
      return;
    }

    map.addSource("parcels", {
      type: "geojson",
      data: parcels as unknown as GeoJSON.FeatureCollection,
    });

    map.addLayer({
      id: "parcels-fill",
      type: "fill",
      source: "parcels",
      paint: {
        "fill-color": "#3b82f6",
        "fill-opacity": 0.25,
      },
    });

    map.addLayer({
      id: "parcels-outline",
      type: "line",
      source: "parcels",
      paint: {
        "line-color": "#60a5fa",
        "line-width": 2,
      },
    });

    sourceAdded.current = true;
  }, [parcels, mapReady]);

  useEffect(() => {
    updateParcels();
  }, [updateParcels]);

  // --- 3. Fit to parcels bounds when new data loads ---
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !parcels || parcels.features.length === 0 || !mapReady)
      return;

    // Compute bounds from feature geometries
    try {
      const bounds = new maplibregl.LngLatBounds();
      let hasCoord = false;
      for (const feature of parcels.features) {
        if (
          feature.geometry.type === "Polygon" ||
          feature.geometry.type === "MultiPolygon"
        ) {
          const coords =
            feature.geometry.type === "Polygon"
              ? feature.geometry.coordinates[0]
              : feature.geometry.coordinates.flat(1)[0];
          if (coords) {
            for (const coord of coords) {
              bounds.extend(coord as [number, number]);
              hasCoord = true;
            }
          }
        }
      }
      if (hasCoord) {
        map.fitBounds(bounds, { padding: 60, animate: true, maxZoom: 14 });
      }
    } catch {
      // silent — don't break map if bounds computation fails
    }
  }, [parcels, mapReady]);

  return (
    <div className="relative flex-1">
      {/* Loading overlay */}
      {loading && (
        <div className="absolute inset-0 z-10 flex items-center justify-center bg-gray-900/40">
          <div className="rounded bg-gray-800 px-4 py-2 text-sm text-gray-200 shadow-lg">
            Loading parcels…
          </div>
        </div>
      )}
      <div ref={containerRef} className="h-full w-full" />
    </div>
  );
}
