import React from "react";
import { CircleMarker, MapContainer, TileLayer, Tooltip } from "react-leaflet";
import type { CountryItem } from "../types/api";
import { COUNTRY_GEO } from "../utils/countryGeo";
import { formatCompactMoney, formatMoney } from "../utils/format";

interface WorldAidMapProps {
  countries: CountryItem[];
  metric: "weighted_net_disbursement" | "weighted_budget";
  selectedCountry: string | null;
  onSelectCountry: (countryCode: string) => void;
  darkMode: boolean;
  tileProvider?: "carto" | "osm";
}

export const WorldAidMap: React.FC<WorldAidMapProps> = ({
  countries,
  metric,
  selectedCountry,
  onSelectCountry,
  darkMode,
  tileProvider = "carto",
}) => {
  const mappable = countries
    .map((c) => {
      const geo = COUNTRY_GEO[c.country_code];
      if (!geo) return null;
      return { ...c, ...geo, val: c[metric] || 0 };
    })
    .filter((x): x is NonNullable<typeof x> => x !== null && x.val > 0);

  const maxVal = Math.max(1, ...mappable.map((m) => m.val));

  const tileUrl =
    tileProvider === "osm"
      ? "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
      : darkMode
        ? "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
        : "https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png";
  const attribution =
    tileProvider === "osm"
      ? '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
      : '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; CARTO';

  return (
    <div className="h-[480px] w-full overflow-hidden rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface-2)]">
      <MapContainer center={[20, 45]} zoom={2} minZoom={2} scrollWheelZoom className="h-full w-full">
        <TileLayer attribution={attribution} url={tileUrl} />
        {mappable.map((c) => {
          const ratio = Math.log10(c.val + 1) / Math.log10(maxVal + 1);
          const radius = Math.max(5, Math.min(28, 5 + ratio * 23));
          const isSelected = selectedCountry === c.country_code;
          return (
            <CircleMarker
              key={c.country_code}
              center={[c.lat, c.lng]}
              radius={radius}
              pathOptions={{
                color: isSelected ? "#d69e2e" : metric === "weighted_net_disbursement" ? "#2f5e4e" : "#5a5955",
                fillColor: isSelected ? "#d69e2e" : metric === "weighted_net_disbursement" ? "#8fa68e" : "#78756e",
                fillOpacity: isSelected ? 0.85 : 0.6,
                weight: isSelected ? 2.5 : 1.5,
              }}
              eventHandlers={{
                click: () => onSelectCountry(c.country_code),
              }}
            >
              <Tooltip direction="top" offset={[0, -4]}>
                <div className="text-xs">
                  <div className="font-bold">
                    {c.name} ({c.country_code})
                  </div>
                  <div>Activities: {c.activity_count.toLocaleString()}</div>
                  <div>Weighted Budget: {formatCompactMoney(c.weighted_budget, c.currency)}</div>
                  <div>Weighted Net Tx: {formatCompactMoney(c.weighted_net_disbursement, c.currency)}</div>
                  <div className="text-[10px] text-slate-500 mt-0.5">
                    Exact: {formatMoney(c.val, c.currency)}
                  </div>
                </div>
              </Tooltip>
            </CircleMarker>
          );
        })}
      </MapContainer>
    </div>
  );
};
