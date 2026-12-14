import React, { useEffect, useState } from "react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type {
  CountriesResponse,
  CountryItem,
  DonorItem,
  FundingGapsResponse,
  SectorItem,
  StakeholderNetworkResponse,
  SubnationalGeoResponse,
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
  const [tileProvider, setTileProvider] = useState<"carto" | "osm">("osm");
  const [compareCountryCode, setCompareCountryCode] = useState<string>("");
  const [network, setNetwork] = useState<StakeholderNetworkResponse | null>(null);
  const [subgeo, setSubgeo] = useState<SubnationalGeoResponse | null>(null);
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
      api.getStakeholderNetwork({
        country_code: filters.country || "IN",
        donor: filters.donor || undefined,
        limit: 10,
      }).catch(() => null),
      api.getSubnationalGeospatial(15, filters.sector || undefined).catch(() => null),
    ])
      .then(([ctryRes, donRes, secRes, gapRes, netRes, subRes]) => {
        if (!cancelled) {
          setData(ctryRes);
          setDonors(donRes.items);
          setSectors(secRes.items);
          setGaps(gapRes);
          setNetwork(netRes);
          setSubgeo(subRes);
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
  const primaryCompareRow = selectedRow || data.items.find((c) => c.country_code === "IN") || data.items[0] || null;
  const compareRow = compareCountryCode
    ? data.items.find((c) => c.country_code === compareCountryCode) || null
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

        <div className="flex flex-wrap items-center gap-2 text-[13px]">
          <select
            aria-label="Map Sector Preset"
            value={filters.sector || ""}
            onChange={(e) => setSector(e.target.value)}
            className="min-h-[38px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
          >
            <option value="">All Sectors (Quick Filter)</option>
            <option value="health">Health &amp; Population</option>
            <option value="education">Education &amp; Training</option>
            <option value="water">Water &amp; Sanitation (WASH)</option>
            <option value="energy">Energy &amp; Climate</option>
            <option value="agriculture">Agriculture &amp; Rural</option>
            <option value="government">Governance &amp; Civil Society</option>
          </select>

          <select
            aria-label="Map Donor Quick Filter"
            value={filters.donor || ""}
            onChange={(e) => setDonor(e.target.value)}
            className="min-h-[38px] max-w-[220px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
          >
            <option value="">All Donors (Quick Filter)</option>
            {donors.map((d) => (
              <option key={d.reporting_org_ref} value={d.reporting_org_name}>
                {d.reporting_org_name.slice(0, 36)}
              </option>
            ))}
          </select>

          <select
            aria-label="Compare Second Country"
            value={compareCountryCode}
            onChange={(e) => setCompareCountryCode(e.target.value)}
            className="min-h-[38px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
          >
            <option value="">Compare Country vs…</option>
            {data.items.slice(0, 50).map((c) => (
              <option key={c.country_code} value={c.country_code}>
                {c.country_code} ({formatCompactMoney(c.weighted_net_disbursement, data.currency)})
              </option>
            ))}
          </select>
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

      {primaryCompareRow && compareRow && (
        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5 space-y-3">
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-[15px] font-medium">
              2-Country Geospatial Comparison ({primaryCompareRow.country_code} vs {compareRow.country_code} · {data.currency})
            </h2>
            <button
              type="button"
              onClick={() => setCompareCountryCode("")}
              className="text-[13px] text-[var(--p-accent)] hover:underline"
            >
              Close comparison
            </button>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-[13px]">
            {[primaryCompareRow, compareRow].map((row) => (
              <div key={row.country_code} className="rounded-[6px] border border-[var(--p-hairline)] p-4 space-y-1.5">
                <div className="font-mono font-semibold text-[15px] text-[var(--p-accent)]">{row.country_code}</div>
                <div className="flex justify-between">
                  <span className="text-[var(--p-muted)]">Activities:</span>
                  <span className="font-mono">{row.activity_count.toLocaleString()}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-[var(--p-muted)]">Weighted Effective Budget:</span>
                  <span className="font-mono">{formatMoney(row.weighted_budget, data.currency)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-[var(--p-muted)]">Weighted Net Disbursement:</span>
                  <span className="font-mono">{formatMoney(row.weighted_net_disbursement, data.currency)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-[var(--p-muted)]">Unweighted Project Exposure:</span>
                  <span className="font-mono">{formatCompactMoney(row.unweighted_budget_exposure, data.currency)}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {network && network.items.length > 0 && (
        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-[15px] font-medium">
                Donor-to-Recipient Stakeholder Flows ({filters.country || "IN"} · Gold Layer)
              </h2>
              <p className="text-[13px] text-[var(--p-muted)]">
                Top IATI provider → receiver financial edges anchored in {filters.country || "IN"} (USD-normalised Gold graph;{" "}
                {network.total_edges.toLocaleString()} matching edges).
              </p>
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-[13px] border-collapse">
              <thead>
                <tr className="border-b border-[var(--p-hairline)] text-left text-[var(--p-muted)]">
                  <th className="py-2 pr-3 font-medium">Reporting Donor</th>
                  <th className="py-2 pr-3 font-medium">Provider</th>
                  <th className="py-2 pr-3 font-medium">Receiver / Implementer</th>
                  <th className="py-2 pr-3 font-medium">Domain</th>
                  <th className="py-2 pr-3 font-medium text-right">Activities</th>
                  <th className="py-2 font-medium text-right">Weighted Disb. (USD)</th>
                </tr>
              </thead>
              <tbody>
                {network.items.slice(0, 8).map((edge, idx) => (
                  <tr key={`${edge.reporting_org_ref}-${edge.receiver_label}-${idx}`} className="border-b border-[var(--p-hairline)]/60">
                    <td className="py-2 pr-3">{edge.reporting_org_name}</td>
                    <td className="py-2 pr-3 text-[var(--p-muted)]">{edge.provider_label}</td>
                    <td className="py-2 pr-3 font-medium">{edge.receiver_label}</td>
                    <td className="py-2 pr-3 font-mono text-[12px]">{edge.sector_domain}</td>
                    <td className="py-2 pr-3 font-mono text-right">{edge.activity_count.toLocaleString()}</td>
                    <td className="py-2 font-mono text-right">{formatCompactMoney(edge.weighted_disbursement_usd, "USD")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {subgeo && subgeo.flow_separation.length > 0 && (
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
          <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5 space-y-2">
            <h2 className="text-[15px] font-medium">
              Separated IATI Financial Flows (Commitments vs. Disbursements vs. Expenditure)
            </h2>
            <p className="text-[12px] text-[var(--p-muted)]">
              Extracted from Activity.csv embedded transactions (all historical years) keeping Commitments (Types 2 &amp; 11),
              Disbursements (Type 3), and Actual Expenditures (Type 4) strictly separate by native currency.
            </p>
            <div className="overflow-x-auto">
              <table className="w-full text-[12px] border-collapse">
                <thead>
                  <tr className="border-b border-[var(--p-hairline)] text-left text-[var(--p-muted)]">
                    <th className="py-1.5 pr-2">Flow Category</th>
                    <th className="py-1.5 pr-2">CCY</th>
                    <th className="py-1.5 pr-2 text-right">Acts</th>
                    <th className="py-1.5 pr-2 text-right">Native Sum</th>
                    <th className="py-1.5 text-right">FX USD</th>
                  </tr>
                </thead>
                <tbody>
                  {subgeo.flow_separation.slice(0, 12).map((f, idx) => (
                    <tr key={`${f.flow_category}-${f.currency}-${idx}`} className="border-b border-[var(--p-hairline)]/60">
                      <td className="py-1.5 pr-2 font-medium">{f.flow_category}</td>
                      <td className="py-1.5 pr-2 font-mono">{f.currency}</td>
                      <td className="py-1.5 pr-2 text-right font-mono">{f.activity_count.toLocaleString()}</td>
                      <td className="py-1.5 pr-2 text-right font-mono">{formatCompactMoney(f.native_amount, f.currency)}</td>
                      <td className="py-1.5 text-right font-mono">
                        {f.fx_converted_usd !== null ? formatCompactMoney(f.fx_converted_usd, "USD") : "No rate"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5 space-y-2">
            <h2 className="text-[15px] font-medium">
              Subnational Geocoded Project Hotspots ({subgeo.summary.geocoded_activities?.toLocaleString()} Geocoded Activities · {subgeo.summary.total_subnational_pins?.toLocaleString()} Pins)
            </h2>
            <p className="text-[12px] text-[var(--p-muted)]">
              Verified IATI coordinate clusters (<code>location_point_pos</code>) aggregated into spatial clusters.
            </p>
            <div className="overflow-x-auto">
              <table className="w-full text-[12px] border-collapse">
                <thead>
                  <tr className="border-b border-[var(--p-hairline)] text-left text-[var(--p-muted)]">
                    <th className="py-1.5 pr-2">Location</th>
                    <th className="py-1.5 pr-2">Coords</th>
                    <th className="py-1.5 pr-2 text-right">Acts</th>
                    <th className="py-1.5 text-right">Est. Disb (USD)</th>
                  </tr>
                </thead>
                <tbody>
                  {subgeo.clusters.slice(0, 12).map((c, idx) => (
                    <tr key={`${c.lat_grid}-${c.lon_grid}-${idx}`} className="border-b border-[var(--p-hairline)]/60">
                      <td className="py-1.5 pr-2 font-medium truncate max-w-[180px]">{c.representative_location}</td>
                      <td className="py-1.5 pr-2 font-mono text-[11px]">{c.lat_grid}, {c.lon_grid}</td>
                      <td className="py-1.5 pr-2 text-right font-mono">{c.activity_count.toLocaleString()}</td>
                      <td className="py-1.5 text-right font-mono">{formatCompactMoney(c.estimated_site_disbursement_usd, "USD")}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      <div className="space-y-2">
        <h2 className="text-[15px] font-medium">Country Allocation &amp; Disbursement Table ({data.currency})</h2>
        <DataTable columns={cols} rows={data.items} rowKey={(r) => r.country_code} />
      </div>
    </div>
  );
};
