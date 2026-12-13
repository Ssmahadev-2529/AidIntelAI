import React, { useEffect, useState } from "react";
import { CircleMarker, MapContainer, TileLayer, Tooltip } from "react-leaflet";
import { api } from "../services/api";
import type { DevCountryItem, DevMismatchResponse } from "../types/api";
import { COUNTRY_GEO } from "../utils/countryGeo";
import { KpiCard } from "../components/KpiCard";
import { ProvenanceBanner } from "../components/ProvenanceBanner";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney } from "../utils/format";

const CATEGORY_COLOR: Record<string, string> = {
  HIGH_NEED_LOW_AID_IN_PORTFOLIO: "#9b2c2c",
  LOW_NEED_HIGH_AID_IN_PORTFOLIO: "#b7791f",
  HIGH_NEED_HIGH_AID: "#2f5e4e",
  BALANCED_OR_LOW_EXPOSURE: "#5a5955",
  DATASET_ANCHOR_PORTFOLIO: "#2563eb",
  INSUFFICIENT_DATA: "#9ca3af",
};

export const DevMismatchMapPage: React.FC = () => {
  const [scope, setScope] = useState<"multi_country_co_recipient" | "all_countries">("multi_country_co_recipient");
  const [categoryFilter, setCategoryFilter] = useState<string>("");
  const [selectedCode, setSelectedCode] = useState<string>("CF");
  const [data, setData] = useState<DevMismatchResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getDevAllocationMismatch({
        scope,
        mismatch_category: categoryFilter || undefined,
        page: 1,
        page_size: 200,
      })
      .then((res) => {
        if (!cancelled) setData(res);
      })
      .catch((e: Error) => {
        if (!cancelled) setError(e.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [scope, categoryFilter]);

  if (loading) return <LoadingState label="Rendering geographic Development Need vs. Aid Mismatch map..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const mappable = data.items
    .map((c) => {
      const geo = COUNTRY_GEO[c.country_code];
      return geo ? { ...c, ...geo } : null;
    })
    .filter((x): x is NonNullable<typeof x> => x !== null);

  const selected: DevCountryItem | null =
    data.items.find((c) => c.country_code === selectedCode) || data.items[0] || null;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3">
        <div className="flex flex-wrap items-center gap-2 text-[13px]">
          <span className="font-medium text-[var(--p-muted)]">Mismatch Category:</span>
          <select
            aria-label="Mismatch category filter"
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="min-h-[36px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
          >
            <option value="">All Categories</option>
            <option value="HIGH_NEED_LOW_AID_IN_PORTFOLIO">High Need / Low Aid (Underserved in Portfolio)</option>
            <option value="LOW_NEED_HIGH_AID_IN_PORTFOLIO">Low Need / High Aid</option>
            <option value="HIGH_NEED_HIGH_AID">High Need / High Aid (Aligned)</option>
            <option value="BALANCED_OR_LOW_EXPOSURE">Balanced / Low Exposure</option>
            <option value="INSUFFICIENT_DATA">Insufficient WDI Data</option>
          </select>
        </div>

        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setScope("multi_country_co_recipient")}
            className={`ts-btn min-h-[36px] px-3 rounded-[4px] text-[13px] font-medium border ${
              scope === "multi_country_co_recipient"
                ? "bg-[var(--p-accent)] text-[var(--p-accent-ink)] border-[var(--p-accent)]"
                : "border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
            }`}
          >
            Co-Recipients (Excl. IN)
          </button>
          <button
            type="button"
            onClick={() => setScope("all_countries")}
            className={`ts-btn min-h-[36px] px-3 rounded-[4px] text-[13px] font-medium border ${
              scope === "all_countries"
                ? "bg-[var(--p-accent)] text-[var(--p-accent-ink)] border-[var(--p-accent)]"
                : "border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
            }`}
          >
            All 185 Countries
          </button>
        </div>
      </div>

      {/* Zero-Key OpenStreetMap Mismatch Leaflet Map */}
      <div className="h-[460px] w-full overflow-hidden rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface-2)]">
        <MapContainer center={[16, 22]} zoom={2} minZoom={2} scrollWheelZoom className="h-full w-full">
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {mappable.map((c) => {
            const color = CATEGORY_COLOR[c.mismatch_category] || "#5a5955";
            const radius = c.need_index !== null ? Math.max(5, Math.min(18, 4 + (c.need_index / 100) * 14)) : 5;
            const isSel = selected?.country_code === c.country_code;
            return (
              <CircleMarker
                key={c.country_code}
                center={[c.lat, c.lng]}
                radius={isSel ? radius + 3 : radius}
                pathOptions={{
                  color: isSel ? "#d69e2e" : color,
                  fillColor: color,
                  fillOpacity: isSel ? 0.9 : 0.65,
                  weight: isSel ? 2.5 : 1.2,
                }}
                eventHandlers={{ click: () => setSelectedCode(c.country_code) }}
              >
                <Tooltip direction="top" offset={[0, -6]}>
                  <div className="text-xs space-y-0.5">
                    <div className="font-bold">
                      {c.name} ({c.country_code})
                    </div>
                    <div>Need Index: {c.need_index?.toFixed(2) ?? "Insufficient Data"}</div>
                    <div>Aid / Capita: {c.aid_per_capita_usd !== null ? `$${c.aid_per_capita_usd.toFixed(4)}` : "N/A"}</div>
                    <div>Mismatch Score: {c.mismatch_score !== null ? c.mismatch_score.toFixed(2) : "N/A"}</div>
                    <div>Class: {c.mismatch_category}</div>
                  </div>
                </Tooltip>
              </CircleMarker>
            );
          })}
        </MapContainer>
      </div>

      <div className="flex flex-wrap gap-4 text-[12px] text-[var(--p-muted)] px-1">
        <span><span className="inline-block w-2.5 h-2.5 rounded-full bg-[#9b2c2c] mr-1.5" />High Need / Low Aid</span>
        <span><span className="inline-block w-2.5 h-2.5 rounded-full bg-[#b7791f] mr-1.5" />Low Need / High Aid</span>
        <span><span className="inline-block w-2.5 h-2.5 rounded-full bg-[#2f5e4e] mr-1.5" />High Need / High Aid</span>
        <span><span className="inline-block w-2.5 h-2.5 rounded-full bg-[#5a5955] mr-1.5" />Balanced / Low Exposure</span>
        <span><span className="inline-block w-2.5 h-2.5 rounded-full bg-[#9ca3af] mr-1.5" />Insufficient WDI Data</span>
      </div>

      {selected && (
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
          <KpiCard
            label={`Selected: ${selected.country_name}`}
            value={selected.need_index !== null ? `Need ${selected.need_index.toFixed(2)}` : "Insufficient"}
            subtitle={`${selected.region_name || "Unclassified"} · ${selected.income_level_name || "Unclassified"}`}
            accent="blue"
          />
          <KpiCard
            label="Mismatch Score"
            value={selected.mismatch_score !== null ? `${selected.mismatch_score > 0 ? "+" : ""}${selected.mismatch_score.toFixed(2)}` : "N/A"}
            subtitle={selected.mismatch_category}
            accent="rose"
          />
          <KpiCard
            label="Aid Intensity (USD)"
            value={selected.aid_per_capita_usd !== null ? `$${selected.aid_per_capita_usd.toFixed(4)} / cap` : "N/A"}
            subtitle={`Total Net: ${formatCompactMoney(selected.weighted_disbursement_usd, "USD")}`}
            accent="emerald"
          />
          <KpiCard
            label="Donor Concentration"
            value={selected.donor_hhi !== null ? `HHI ${selected.donor_hhi.toFixed(0)}` : "N/A"}
            subtitle={`${selected.donor_count} donors across ${selected.activity_count} activities`}
            accent="slate"
          />
        </div>
      )}

      <ProvenanceBanner provenance={data.provenance} />
    </div>
  );
};
