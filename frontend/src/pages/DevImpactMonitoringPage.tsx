import React, { useEffect, useState } from "react";
import { api } from "../services/api";
import type { DevCountryItem, ImpactMonitoringResponse } from "../types/api";
import { KpiCard } from "../components/KpiCard";
import { PlotlyChart } from "../components/PlotlyChart";
import { ProvenanceBanner } from "../components/ProvenanceBanner";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney } from "../utils/format";

export const DevImpactMonitoringPage: React.FC = () => {
  const [countries, setCountries] = useState<DevCountryItem[]>([]);
  const [countryCode, setCountryCode] = useState("IN");
  const [data, setData] = useState<ImpactMonitoringResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getDevNeedIndex({ scope: "all_countries", page: 1, page_size: 200 })
      .then((res) => setCountries(res.items))
      .catch(() => {});
  }, []);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getImpactMonitoring(countryCode)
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
  }, [countryCode]);

  if (loading && !data) return <LoadingState label="Loading longitudinal WDI outcome deltas and completion rates..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3">
        <div className="flex items-center gap-2 text-[13px]">
          <label htmlFor="impact-country-sel" className="font-medium text-[var(--p-muted)]">
            Monitor Country:
          </label>
          <select
            id="impact-country-sel"
            value={countryCode}
            onChange={(e) => setCountryCode(e.target.value)}
            className="min-h-[36px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface-2)] text-[var(--p-ink)]"
          >
            {countries.map((c) => (
              <option key={c.country_code} value={c.country_code}>
                {c.country_code} · {c.country_name}
              </option>
            ))}
          </select>
        </div>
        <div className="text-[12px] text-[var(--p-muted)]">
          Portfolio Completion Rate (Closed + Finalisation):{" "}
          <strong className="font-mono text-[var(--p-ink)]">{data.completion_rate_pct}%</strong>
        </div>
      </div>

      <div className="rounded-[8px] border border-amber-500/30 bg-amber-500/10 px-4 py-3 text-[12px] text-[var(--p-ink)]">
        <strong>Non-Causal Monitoring Boundary:</strong> {data.non_causal_disclaimer}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
        <KpiCard
          label="Tracked Activities"
          value={data.total_activities.toLocaleString()}
          subtitle={`Closed/Finalisation: ${data.completion_rate_pct}%`}
          accent="blue"
        />
        <KpiCard
          label="Cumulative Net Aid (USD)"
          value={formatCompactMoney(data.country.weighted_disbursement_usd, "USD")}
          subtitle={`Aid/Capita: $${data.country.aid_per_capita_usd?.toFixed(2) ?? "N/A"}`}
          accent="emerald"
        />
        <KpiCard
          label="WDI Need Index"
          value={data.country.need_index !== null ? `${data.country.need_index.toFixed(2)} / 100` : "N/A"}
          subtitle={`${data.wdi_outcome_deltas.length} longitudinal series (2015–2025)`}
          accent="amber"
        />
        <KpiCard
          label="Favorable Outcome Deltas"
          value={`${data.wdi_outcome_deltas.filter((d) => d.improved).length} / ${data.wdi_outcome_deltas.length}`}
          subtitle="Observed 2015->Latest directional improvements"
          accent="slate"
        />
      </div>

      {/* WDI Outcome Trajectory Cards */}
      <section className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {data.wdi_outcome_deltas.map((d) => (
          <div key={d.indicator_code} className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-4 space-y-1.5">
            <div className="flex items-center justify-between gap-2">
              <span className="font-mono text-xs font-semibold text-[var(--p-accent)]">{d.indicator_code}</span>
              <span className={`text-xs font-semibold px-2 py-0.5 rounded ${d.improved ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300" : "bg-amber-500/15 text-amber-700 dark:text-amber-300"}`}>
                {d.improved ? "Favorable Shift" : "Watch / Adverse"}
              </span>
            </div>
            <div className="text-[13px] font-medium text-[var(--p-ink)]">{d.label}</div>
            <div className="text-lg font-mono font-medium text-[var(--p-ink)]">
              {d.baseline_value} ({d.baseline_year}) -&gt; {d.latest_value} ({d.latest_year})
            </div>
            <div className="text-[12px] text-[var(--p-muted)] font-mono">
              Net Delta: {d.absolute_change > 0 ? `+${d.absolute_change}` : d.absolute_change} ({d.observations} yearly obs)
            </div>
          </div>
        ))}
      </section>

      <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
        <h2 className="text-[15px] font-medium text-[var(--p-ink)]">
          Cumulative Aid Disbursement vs. Annual Flow ({data.country.country_name})
        </h2>
        <PlotlyChart
          height={320}
          data={[
            {
              type: "bar",
              name: "Annual Net Disb. (USD)",
              x: data.annual_series.map((r) => r.year),
              y: data.annual_series.map((r) => r.weighted_disbursement_usd || 0),
              marker: { color: "#8fa68e" },
            },
            {
              type: "scatter",
              mode: "lines+markers",
              name: "Cumulative Aid (USD)",
              x: data.annual_series.map((r) => r.year),
              y: data.annual_series.map((r) => r.cumulative_disbursement_usd || 0),
              line: { color: "#2f5e4e", width: 2.5 },
            },
          ]}
          layout={{
            margin: { l: 64, r: 20, t: 12, b: 44 },
            yaxis: { title: { text: "USD" } },
            legend: { orientation: "h", y: -0.18 },
          }}
        />
      </div>

      <ProvenanceBanner provenance={data.provenance} />
    </div>
  );
};
