import React, { useEffect, useState } from "react";
import { api } from "../services/api";
import type { DevCountryAnalysisResponse, DevCountryItem, WdiIndicatorSpec } from "../types/api";
import { KpiCard } from "../components/KpiCard";
import { PlotlyChart } from "../components/PlotlyChart";
import { ProvenanceBanner } from "../components/ProvenanceBanner";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney } from "../utils/format";

export const DevCountryAnalysisPage: React.FC = () => {
  const [countryCode, setCountryCode] = useState("CF");
  const [compareCode, setCompareCode] = useState("IN");
  const [countries, setCountries] = useState<DevCountryItem[]>([]);
  const [catalog, setCatalog] = useState<WdiIndicatorSpec[]>([]);
  const [weights, setWeights] = useState<Record<string, number>>({});
  const [detail, setDetail] = useState<DevCountryAnalysisResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      api.getDevNeedIndex({ scope: "all_countries", page: 1, page_size: 200 }),
      api.getDevIndicators(),
    ])
      .then(([n, ind]) => {
        setCountries(n.items);
        setCatalog(ind.items.filter((x) => x.direction !== "denominator_only"));
        const initW: Record<string, number> = {};
        ind.items
          .filter((x) => x.direction !== "denominator_only")
          .forEach((x) => {
            initW[x.indicator_code] = x.default_weight;
          });
        setWeights(initW);
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    const hasCustomW = Object.keys(weights).length > 0 && Object.values(weights).some((v) => v > 0);
    api
      .getDevCountryAnalysis({
        country_code: countryCode,
        compare_code: compareCode || undefined,
        weights: hasCustomW ? JSON.stringify(weights) : undefined,
      })
      .then((res) => {
        if (!cancelled) setDetail(res);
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
  }, [countryCode, compareCode, weights]);

  if (loading && !detail) return <LoadingState label="Computing country WDI Need Index & historical aid series..." />;
  if (error) return <ErrorState message={error} />;
  if (!detail) return null;

  const c = detail.country;
  const cmp = detail.compare_country;
  const hist = detail.historical_trend;
  const indEntries = Object.entries(c.indicators).filter(([, v]) => v.domain !== "denominator");

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-3 rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-4">
        <div className="flex items-center gap-2 text-[13px]">
          <label htmlFor="primary-country-sel" className="font-medium text-[var(--p-muted)]">
            Primary Country:
          </label>
          <select
            id="primary-country-sel"
            value={countryCode}
            onChange={(e) => setCountryCode(e.target.value)}
            className="min-h-[38px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
          >
            {countries.map((item) => (
              <option key={item.country_code} value={item.country_code}>
                {item.country_code} · {item.country_name}
              </option>
            ))}
          </select>
        </div>

        <div className="flex items-center gap-2 text-[13px]">
          <label htmlFor="compare-country-sel" className="font-medium text-[var(--p-muted)]">
            Compare Against:
          </label>
          <select
            id="compare-country-sel"
            value={compareCode}
            onChange={(e) => setCompareCode(e.target.value)}
            className="min-h-[38px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
          >
            <option value="">None</option>
            {countries.map((item) => (
              <option key={item.country_code} value={item.country_code}>
                {item.country_code} · {item.country_name}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
        <KpiCard
          label={`${c.country_name} Need Index`}
          value={c.need_index !== null ? `${c.need_index.toFixed(2)} / 100` : "Insufficient"}
          subtitle={`${c.valid_indicator_count}/9 WDI indicators · Coverage ${c.active_weight_coverage_pct}%`}
          accent="rose"
        />
        <KpiCard
          label="Weighted Net Aid (USD)"
          value={formatCompactMoney(c.weighted_disbursement_usd, "USD")}
          subtitle={`Aid/Capita: $${c.aid_per_capita_usd?.toFixed(4) ?? "N/A"} · % GDP: ${c.aid_pct_of_gdp?.toFixed(4) ?? "N/A"}%`}
          accent="emerald"
        />
        <KpiCard
          label="Mismatch Score"
          value={c.mismatch_score !== null ? `${c.mismatch_score > 0 ? "+" : ""}${c.mismatch_score.toFixed(2)}` : "N/A"}
          subtitle={c.mismatch_category}
          accent="amber"
        />
        <KpiCard
          label="Donor Concentration (HHI)"
          value={c.donor_hhi !== null ? `${c.donor_hhi.toFixed(0)} / 10,000` : "N/A"}
          subtitle={`${c.donor_count} donors · Top: ${c.top_donor_ref || "N/A"}`}
          accent="slate"
        />
      </div>

      {/* Configurable Indicator Weights Panel */}
      {catalog.length > 0 && (
        <section className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-4 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-[14px] font-medium text-[var(--p-ink)]">Configurable Indicator Weights (Live Recalculation)</h2>
              <p className="text-[12px] text-[var(--p-muted)]">
                Adjust domain weights dynamically (weights auto-normalize across observed non-null indicators per country)
              </p>
            </div>
            <button
              type="button"
              onClick={() => {
                const defW: Record<string, number> = {};
                catalog.forEach((s) => (defW[s.indicator_code] = s.default_weight));
                setWeights(defW);
              }}
              className="ts-btn px-3 py-1.5 rounded-[4px] text-[12px] border border-[var(--p-hairline-strong)]"
            >
              Reset Default Weights
            </button>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
            {catalog.map((s) => (
              <label key={s.indicator_code} className="text-[12px] space-y-1">
                <span className="block font-medium text-[var(--p-ink)] truncate" title={s.indicator_name}>
                  {s.indicator_code} ({s.domain})
                </span>
                <input
                  type="number"
                  step="0.05"
                  min="0"
                  max="1"
                  value={weights[s.indicator_code] ?? s.default_weight}
                  onChange={(e) =>
                    setWeights((prev) => ({
                      ...prev,
                      [s.indicator_code]: Math.max(0, Number(e.target.value) || 0),
                    }))
                  }
                  className="w-full px-2 py-1 font-mono rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface-2)] text-[var(--p-ink)]"
                />
              </label>
            ))}
          </div>
        </section>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium text-[var(--p-ink)]">
            Indicator Need Contributions ({c.country_code}{cmp ? ` vs ${cmp.country_code}` : ""})
          </h2>
          <p className="text-[12px] text-[var(--p-muted)] mb-2">
            Normalized indicator severity (0–100) per World Bank WDI indicator
          </p>
          <PlotlyChart
            height={340}
            data={[
              {
                type: "bar",
                name: c.country_name,
                x: indEntries.map(([code]) => code),
                y: indEntries.map(([, v]) => v.need_norm ?? 0),
                marker: { color: "#9b2c2c" },
              },
              ...(cmp
                ? [
                    {
                      type: "bar" as const,
                      name: cmp.country_name,
                      x: indEntries.map(([code]) => code),
                      y: indEntries.map(([code]) => cmp.indicators[code]?.need_norm ?? 0),
                      marker: { color: "#2f5e4e" },
                    },
                  ]
                : []),
            ]}
            layout={{
              barmode: "group",
              margin: { l: 48, r: 16, t: 12, b: 84 },
              yaxis: { title: { text: "Need Severity (0–100)" }, range: [0, 105] },
              legend: { orientation: "h", y: -0.28 },
            }}
          />
        </div>

        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium text-[var(--p-ink)]">
            Historical Disbursements &amp; Aid Per Capita ({c.country_code}, 2015–2026)
          </h2>
          <p className="text-[12px] text-[var(--p-muted)] mb-2">
            Annual FX-converted weighted USD disbursements vs. planned budgets
          </p>
          <PlotlyChart
            height={340}
            data={[
              {
                type: "bar",
                name: "Weighted Budget (USD)",
                x: hist.map((r) => r.year),
                y: hist.map((r) => r.weighted_budget_usd || 0),
                marker: { color: "#5a5955" },
              },
              {
                type: "scatter",
                mode: "lines+markers",
                name: "Net Disbursement (USD)",
                x: hist.map((r) => r.year),
                y: hist.map((r) => r.weighted_disbursement_usd || 0),
                line: { color: "#2f5e4e", width: 2.5 },
              },
            ]}
            layout={{
              margin: { l: 64, r: 20, t: 12, b: 48 },
              yaxis: { title: { text: "USD" } },
              legend: { orientation: "h", y: -0.18 },
            }}
          />
        </div>
      </div>

      {/* Indicator Evidence Table with exact Observation Years */}
      <section className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] overflow-x-auto">
        <table className="w-full text-[13px] border-collapse">
          <thead className="bg-[var(--p-surface-2)] border-b border-[var(--p-hairline)] text-left text-[var(--p-muted)]">
            <tr>
              <th className="py-2.5 px-4">WDI Code</th>
              <th className="py-2.5 px-4">Domain</th>
              <th className="py-2.5 px-4 text-right">Raw Value ({c.country_code})</th>
              <th className="py-2.5 px-4 text-right">Obs. Year</th>
              <th className="py-2.5 px-4 text-right">Need Norm (0–100)</th>
              <th className="py-2.5 px-4 text-right">Index Points</th>
            </tr>
          </thead>
          <tbody>
            {Object.entries(c.indicators).map(([code, r]) => (
              <tr key={code} className="border-b border-[var(--p-hairline)]">
                <td className="py-2 px-4 font-mono font-medium text-[var(--p-ink)]">{code}</td>
                <td className="py-2 px-4 capitalize text-[var(--p-muted)]">{r.domain}</td>
                <td className="py-2 px-4 text-right font-mono">
                  {r.value !== null ? `${r.value.toLocaleString(undefined, { maximumFractionDigits: 2 })} ${r.unit}` : "Missing (Null)"}
                </td>
                <td className="py-2 px-4 text-right font-mono">{r.year ?? "—"}</td>
                <td className="py-2 px-4 text-right font-mono">{r.need_norm !== null ? r.need_norm.toFixed(2) : "—"}</td>
                <td className="py-2 px-4 text-right font-mono">{r.contribution !== null ? r.contribution.toFixed(2) : "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <ProvenanceBanner provenance={detail.provenance} />
    </div>
  );
};
