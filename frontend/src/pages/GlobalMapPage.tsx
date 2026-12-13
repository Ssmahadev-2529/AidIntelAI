import React, { useEffect, useState } from "react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type {
  CountriesResponse,
  CountryItem,
  DonorItem,
  FundingGapsResponse,
  SectorItem,
} from "../types/api";
import { WorldAidMap } from "../components/WorldAidMap";
import { KpiCard } from "../components/KpiCard";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ErrorState, LoadingState } from "../components/StateViews";
import { COUNTRY_GEO } from "../utils/countryGeo";
import { formatCompactMoney, formatMoney, formatPct } from "../utils/format";

export const GlobalMapPage: React.FC = () => {
  const { filters, setCountry, setDonor, setSector, darkMode } = useFilters();
  const [data, setData] = useState<CountriesResponse | null>(null);
  const [donors, setDonors] = useState<DonorItem[]>([]);
  const [sectors, setSectors] = useState<SectorItem[]>([]);
  const [gaps, setGaps] = useState<FundingGapsResponse | null>(null);
  const [metric, setMetric] = useState<"weighted_net_disbursement" | "weighted_budget">("weighted_net_disbursement");
  const [tileProvider, setTileProvider] = useState<"carto" | "osm">("carto");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    Promise.all([
      api.getCountries(filters, 1, 200),
      api.getDonors(filters, 1, 10),
      api.getSectors(filters, 1, 10),
      api.getFundingGaps(filters, "abs_gap", 1, 10),
    ])
      .then(([ctryRes, donRes, secRes, gapRes]) => {
        if (!cancelled) {
          setData(ctryRes);
          setDonors(donRes.items);
          setSectors(secRes.items);
          setGaps(gapRes);
        }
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
  }, [filters]);

  if (loading) return <LoadingState label="Loading geospatial aid coordinates and recipient shares..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const selectedRow = filters.country
    ? data.items.find((c) => c.country_code === filters.country) || null
    : null;

  const unmappedCodes = data.items
    .filter((c) => !COUNTRY_GEO[c.country_code] && (c[metric] || 0) > 0)
    .map((c) => c.country_code);

  const topDonors = [...donors].slice(0, 8).reverse();
  const topSectors = [...sectors].slice(0, 8).reverse();

  const cols: ColumnDef<CountryItem>[] = [
    {
      key: "code",
      header: "ISO-2",
      render: (r) => (
        <button
          type="button"
          onClick={() => setCountry(r.country_code === filters.country ? "" : r.country_code)}
          className="font-mono font-medium text-[var(--p-accent)] hover:underline"
        >
          {r.country_code}
        </button>
      ),
    },
    { key: "acts", header: "Activities", align: "right", render: (r) => r.activity_count.toLocaleString() },
    {
      key: "wb",
      header: `Weighted Budget (${data.currency})`,
      align: "right",
      render: (r) => formatMoney(r.weighted_budget, data.currency),
    },
    {
      key: "wd",
      header: `Weighted Net Disb. (${data.currency})`,
      align: "right",
      render: (r) => formatMoney(r.weighted_net_disbursement, data.currency),
    },
    {
      key: "ub",
      header: "Unweighted Exposure (Budget)",
      align: "right",
      render: (r) => formatCompactMoney(r.unweighted_budget_exposure, data.currency),
    },
  ];

  return (
    <div className="space-y-6">
      <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3 text-[13px] text-[var(--p-ink)]">
        <strong>Dataset Scope Note:</strong> All 8,215 deduplicated IATI activities in this dataset are anchored to India
        (<code>IN</code>); 661 multi-country regional/global activities distribute partner shares across{" "}
        <strong>{data.total}</strong> recipient countries in <strong>{data.currency}</strong> using IATI country
        percentage weights (<code>country_pct / 100</code>) to prevent double-counting.
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2 text-[13px]">
          <span className="font-medium text-[var(--p-muted)]">Metric:</span>
          <button
            type="button"
            onClick={() => setMetric("weighted_net_disbursement")}
            className={`ts-btn min-h-[38px] px-3 rounded-[4px] font-medium border ${
              metric === "weighted_net_disbursement"
                ? "bg-[var(--p-accent)] text-[var(--p-accent-ink)] border-[var(--p-accent)]"
                : "border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
            }`}
          >
            Weighted Net Disbursement
          </button>
          <button
            type="button"
            onClick={() => setMetric("weighted_budget")}
            className={`ts-btn min-h-[38px] px-3 rounded-[4px] font-medium border ${
              metric === "weighted_budget"
                ? "bg-[var(--p-accent)] text-[var(--p-accent-ink)] border-[var(--p-accent)]"
                : "border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
            }`}
          >
            Weighted Effective Budget
          </button>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-[13px]">
          <span className="font-medium text-[var(--p-muted)]">Basemap Tiles:</span>
          <button
            type="button"
            onClick={() => setTileProvider("carto")}
            className={`ts-btn min-h-[38px] px-3 rounded-[4px] font-medium border ${
              tileProvider === "carto"
                ? "bg-[var(--p-accent)] text-[var(--p-accent-ink)] border-[var(--p-accent)]"
                : "border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
            }`}
          >
            CARTO Vector-Style
          </button>
          <button
            type="button"
            onClick={() => setTileProvider("osm")}
            className={`ts-btn min-h-[38px] px-3 rounded-[4px] font-medium border ${
              tileProvider === "osm"
                ? "bg-[var(--p-accent)] text-[var(--p-accent-ink)] border-[var(--p-accent)]"
                : "border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
            }`}
          >
            OpenStreetMap
          </button>
        </div>

        {filters.country && (
          <div className="flex items-center gap-2 text-[13px] bg-[var(--p-surface)] border border-[var(--p-accent)] px-3 py-1.5 rounded-[4px]">
            <span>
              Drilled down to country: <strong>{filters.country}</strong>
            </span>
            <button
              type="button"
              onClick={() => setCountry("")}
              className="text-[var(--p-accent)] font-medium hover:underline"
            >
              Clear selection
            </button>
          </div>
        )}
      </div>

      <WorldAidMap
        countries={data.items}
        metric={metric}
        selectedCountry={filters.country || ""}
        onSelectCountry={(code) => setCountry(code === filters.country ? "" : code)}
        darkMode={darkMode}
        tileProvider={tileProvider}
      />

      {unmappedCodes.length > 0 && (
        <div className="rounded-[8px] border border-[#b7791f]/30 bg-[var(--p-surface)] px-4 py-2.5 text-[13px] text-[var(--p-muted)]">
          <strong>Coordinate Notice:</strong> {unmappedCodes.length} recipient code(s) without centroid coordinates (
          <code className="font-mono">{unmappedCodes.join(", ")}</code>) are excluded from map pins but included in the
          allocation table below.
        </div>
      )}

      {selectedRow && (
        <div className="rounded-[8px] border border-[var(--p-accent)] bg-[var(--p-surface)] p-4 grid grid-cols-1 sm:grid-cols-4 gap-4 text-[13px]">
          <div>
            <div className="text-[var(--p-muted)]">Selected Recipient</div>
            <div className="text-lg font-medium font-mono">{selectedRow.country_code}</div>
          </div>
          <div>
            <div className="text-[var(--p-muted)]">Participating Activities</div>
            <div className="text-lg font-medium font-mono">{selectedRow.activity_count.toLocaleString()}</div>
          </div>
          <div>
            <div className="text-[var(--p-muted)]">Weighted Budget ({selectedRow.currency})</div>
            <div className="text-lg font-medium font-mono text-[var(--p-ink)]">
              {formatCompactMoney(selectedRow.weighted_budget, selectedRow.currency)}
            </div>
          </div>
          <div>
            <div className="text-[var(--p-muted)]">Weighted Net Disb. ({selectedRow.currency})</div>
            <div className="text-lg font-medium font-mono text-[var(--p-accent)]">
              {formatCompactMoney(selectedRow.weighted_net_disbursement, selectedRow.currency)}
            </div>
          </div>
        </div>
      )}

      {/* Funding Gaps, Donor Contributions & Sector Distribution (Scoped to active filters / country) */}
      {gaps && (
        <div className="space-y-3">
          <h2 className="text-[15px] font-medium">
            Funding Gaps &amp; Utilization{" "}
            {filters.country
              ? selectedRow && selectedRow.unweighted_disbursement_exposure > selectedRow.weighted_net_disbursement
                ? `(Participating Projects Involving ${filters.country} — Multi-Country Unweighted Pool)`
                : `(${filters.country})`
              : "(Global Scope)"}{" "}
            · {gaps.currency}
          </h2>
          {filters.country &&
            selectedRow &&
            selectedRow.unweighted_disbursement_exposure > selectedRow.weighted_net_disbursement && (
              <p className="text-[13px] text-[var(--p-muted)]">
                Co-recipient clarification: {filters.country}&apos;s percentage-weighted net disbursement is{" "}
                <strong className="font-mono text-[var(--p-ink)]">
                  {formatMoney(selectedRow.weighted_net_disbursement, selectedRow.currency)}
                </strong>
                , while the full multi-country project pool totals{" "}
                <strong className="font-mono text-[var(--p-ink)]">
                  {formatMoney(selectedRow.unweighted_disbursement_exposure, selectedRow.currency)}
                </strong>
                .
              </p>
            )}
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <KpiCard
              label="Comparable Budget"
              value={formatCompactMoney(gaps.comparable_budget_sum, gaps.currency)}
              subtitle={`${gaps.total_comparable.toLocaleString()} comparable activities`}
              accent="slate"
            />
            <KpiCard
              label="Comparable Net Disb."
              value={formatCompactMoney(gaps.comparable_disbursement_sum, gaps.currency)}
              subtitle={`Window: ${gaps.comparable_window_used || "Outside 2015–2026"}`}
              accent="emerald"
            />
            <KpiCard
              label="Comparable Funding Gap"
              value={formatCompactMoney(gaps.comparable_funding_gap_sum, gaps.currency)}
              subtitle={`Utilization: ${formatPct(gaps.comparable_utilization_pct)}`}
              accent="amber"
            />
            <KpiCard
              label="Unbudgeted Disbursement"
              value={formatCompactMoney(gaps.unbudgeted_disbursement_sum, gaps.currency)}
              subtitle={`${gaps.total_unbudgeted.toLocaleString()} unbudgeted activities`}
              accent="rose"
            />
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <div className="flex items-center justify-between gap-2 mb-1">
            <h2 className="text-[15px] font-medium">
              Donor Funding Contributions ({data.currency})
            </h2>
            {filters.donor && (
              <button
                type="button"
                onClick={() => setDonor("")}
                className="text-[13px] text-[var(--p-accent)] hover:underline"
              >
                Clear donor filter
              </button>
            )}
          </div>
          <p className="text-[13px] text-[var(--p-muted)] mb-2">
            Top donors {filters.country ? `for ${filters.country}` : "across current filters"} ({filters.year_start}–
            {filters.year_end}).
          </p>
          <PlotlyChart
            height={340}
            data={[
              {
                y: topDonors.map((d) =>
                  d.reporting_org_name.length > 30 ? d.reporting_org_name.slice(0, 30) + "…" : d.reporting_org_name
                ),
                x: topDonors.map((d) => d.effective_budget),
                name: "Effective Budget",
                type: "bar",
                orientation: "h",
                marker: { color: "#5a5955" },
              },
              {
                y: topDonors.map((d) =>
                  d.reporting_org_name.length > 30 ? d.reporting_org_name.slice(0, 30) + "…" : d.reporting_org_name
                ),
                x: topDonors.map((d) => d.net_disbursement),
                name: "Net Disbursement",
                type: "bar",
                orientation: "h",
                marker: { color: "#2f5e4e" },
              },
            ]}
            layout={{ barmode: "group", margin: { l: 195, r: 16, t: 16, b: 44 }, xaxis: { title: { text: data.currency } } }}
          />
        </div>

        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <div className="flex items-center justify-between gap-2 mb-1">
            <h2 className="text-[15px] font-medium">
              Sector Distribution ({data.currency})
            </h2>
            {filters.sector && (
              <button
                type="button"
                onClick={() => setSector("")}
                className="text-[13px] text-[var(--p-accent)] hover:underline"
              >
                Clear sector filter
              </button>
            )}
          </div>
          <p className="text-[13px] text-[var(--p-muted)] mb-2">
            Percentage-weighted OECD DAC sectors {filters.country ? `active in ${filters.country}` : "across current filters"}.
          </p>
          <PlotlyChart
            height={340}
            data={[
              {
                y: topSectors.map((s) => (s.sector_name.length > 30 ? s.sector_name.slice(0, 30) + "…" : s.sector_name)),
                x: topSectors.map((s) => s.weighted_budget),
                name: "Weighted Budget",
                type: "bar",
                orientation: "h",
                marker: { color: "#5a5955" },
              },
              {
                y: topSectors.map((s) => (s.sector_name.length > 30 ? s.sector_name.slice(0, 30) + "…" : s.sector_name)),
                x: topSectors.map((s) => s.weighted_net_disbursement),
                name: "Weighted Net Disb.",
                type: "bar",
                orientation: "h",
                marker: { color: "#2f5e4e" },
              },
            ]}
            layout={{ barmode: "group", margin: { l: 195, r: 16, t: 16, b: 44 }, xaxis: { title: { text: data.currency } } }}
          />
        </div>
      </div>

      <div className="space-y-2">
        <h2 className="text-[15px] font-medium">Country Allocation &amp; Disbursement Table ({data.currency})</h2>
        <DataTable columns={cols} rows={data.items} rowKey={(r) => r.country_code} />
      </div>
    </div>
  );
};
