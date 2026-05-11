// ---------------------------------------------------------------------------
// Minimal dark sidebar — filter shell for the planned parcel filters.
// Controls are functional checkboxes/sliders that feed back to the parent.
// ---------------------------------------------------------------------------

import { type ChangeEvent } from "react";

export interface FilterState {
  has_river: boolean | null;
  has_lake: boolean | null;
  has_native_bush: boolean | null;
  has_road_access: boolean | null;
  min_ha: string;
  max_ha: string;
  region: string;
}

interface SidebarProps {
  filters: FilterState;
  onChange: (filters: FilterState) => void;
  parcelCount: number;
}

/** Three-state toggle: null = any, true = yes, false = no */
function TriStateToggle({
  label,
  value,
  onChange,
}: {
  label: string;
  value: boolean | null;
  onChange: (v: boolean | null) => void;
}) {
  const labelMap: Record<string, string> = {
    any: "Any",
    yes: "Yes",
    no: "No",
  };
  const current = value === null ? "any" : value ? "yes" : "no";
  const cycle: Record<string, boolean | null> = {
    any: true,
    yes: false,
    no: null,
  };

  return (
    <div className="flex items-center justify-between">
      <span className="text-xs text-gray-300">{label}</span>
      <button
        type="button"
        onClick={() => onChange(cycle[current] ?? null)}
        className={`rounded px-2 py-0.5 text-xs font-medium transition-colors ${
          current === "any"
            ? "bg-gray-700 text-gray-400"
            : current === "yes"
              ? "bg-blue-700 text-blue-200"
              : "bg-gray-600 text-gray-300"
        }`}
      >
        {labelMap[current]}
      </button>
    </div>
  );
}

export default function Sidebar({
  filters,
  onChange,
  parcelCount,
}: SidebarProps) {
  const set = (patch: Partial<FilterState>) =>
    onChange({ ...filters, ...patch });

  return (
    <aside className="flex w-72 flex-shrink-0 flex-col border-r border-gray-700 bg-gray-900 text-gray-100">
      {/* Header */}
      <div className="border-b border-gray-700 px-4 py-3">
        <h1 className="text-lg font-bold tracking-tight text-white">Kahu</h1>
        <p className="text-xs text-gray-400">NZ Land Parcel Explorer</p>
      </div>

      {/* Filters */}
      <div className="flex-1 space-y-4 overflow-y-auto px-4 py-4">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-gray-500">
          Filters
        </h2>

        {/* Boolean feature toggles */}
        <div className="space-y-2">
          <p className="text-[11px] font-medium text-gray-500">Features</p>
          <TriStateToggle
            label="River access"
            value={filters.has_river}
            onChange={(v) => set({ has_river: v })}
          />
          <TriStateToggle
            label="Lake access"
            value={filters.has_lake}
            onChange={(v) => set({ has_lake: v })}
          />
          <TriStateToggle
            label="Native bush"
            value={filters.has_native_bush}
            onChange={(v) => set({ has_native_bush: v })}
          />
          <TriStateToggle
            label="Road access"
            value={filters.has_road_access}
            onChange={(v) => set({ has_road_access: v })}
          />
        </div>

        {/* Area range */}
        <div className="space-y-2">
          <p className="text-[11px] font-medium text-gray-500">
            Area (hectares)
          </p>
          <div className="flex items-center gap-2">
            <input
              type="number"
              min={0}
              step={0.1}
              placeholder="Min"
              value={filters.min_ha}
              onChange={(e: ChangeEvent<HTMLInputElement>) =>
                set({ min_ha: e.target.value })
              }
              className="w-full rounded border border-gray-600 bg-gray-800 px-2 py-1 text-xs text-gray-200 placeholder-gray-500 focus:border-blue-500 focus:outline-none"
            />
            <span className="text-xs text-gray-500">—</span>
            <input
              type="number"
              min={0}
              step={0.1}
              placeholder="Max"
              value={filters.max_ha}
              onChange={(e: ChangeEvent<HTMLInputElement>) =>
                set({ max_ha: e.target.value })
              }
              className="w-full rounded border border-gray-600 bg-gray-800 px-2 py-1 text-xs text-gray-200 placeholder-gray-500 focus:border-blue-500 focus:outline-none"
            />
          </div>
        </div>

        {/* Region text filter */}
        <div className="space-y-2">
          <p className="text-[11px] font-medium text-gray-500">Region</p>
          <input
            type="text"
            placeholder="e.g. Wellington"
            value={filters.region}
            onChange={(e: ChangeEvent<HTMLInputElement>) =>
              set({ region: e.target.value })
            }
            className="w-full rounded border border-gray-600 bg-gray-800 px-2 py-1 text-xs text-gray-200 placeholder-gray-500 focus:border-blue-500 focus:outline-none"
          />
        </div>
      </div>

      {/* Footer — parcel count */}
      <div className="border-t border-gray-700 px-4 py-2 text-xs text-gray-500">
        {parcelCount} parcel{parcelCount !== 1 ? "s" : ""} visible
      </div>
    </aside>
  );
}
