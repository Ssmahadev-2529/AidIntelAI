import React, { useEffect, useState } from "react";
import { api } from "../services/api";
import type { DevCountryItem, DevIndicatorsResponse, DevMismatchResponse, DevNeedIndexResponse } from "../types/api";
import { KpiCard } from "../components/KpiCard";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ProvenanceBanner } from "../components/ProvenanceBanner";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney } from "../utils/format";

export const DevNeedOverviewPage: React.FC = () => {
  const [scope, setScope] = useState<"multi_country_co_recipient" | "all_countries">("multi_country_co_recipient");
  const [needData, setNeedData] = useState<DevNeedIndexResponse | null>(null);
  const [mismatchData, setMismatchData] = useState<DevMismatchResponse | null>(null);
  const [indMeta, setIndMeta] = useState<DevIndicatorsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    Promise.all([
      api.getDevNeedIndex({ scope, page: 1, page_size: 200 }),
      api.getDevAllocationMismatch({ scope, sort_by: "mismatch_score", page: 1, page_size: 20 }),
      api.getDevIndicators(),
    ])
      .then(([n, m, ind]) => {
        if (!cancelled) {
          setNeedData(n);
          setMismatchData(m);
          setIndMeta(ind);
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
  }, [scope]);

  if (loading) return <LoadingState label="Loading World Bank WDI & Development Need Index outputs..." />;
  if (error) return <ErrorState message={error} />;
  if (!needData || !mismatchData) return null;

  const scoredItems = needData.items.filter((i) => i.need_index !== null);
  const avgAidPc =
    scoredItems.length > 0
      ? scoredItems.reduce((acc, x) => acc + (x.aid_per_capita_usd || 0), 0) / scoredItems.length
      : 0;
  const highNeedLowAidCount = mismatchData.category_counts["HIGH_NEED_LOW_AID_IN_PORTFOLIO"] || 0;

  const topNeed = scoredItems.slice(0, 12).reverse();
  const regions = mismatchData.regional_inequality.slice(0, 10);

  const topCols: ColumnDef<DevCountryItem>[] = [
    {
      key: "country",
      header: "Recipient Country",
      render: (r) => (
        <div>
          <span className="font-mono font-semibold text-[var(--p-accent)] mr-1.5">{r.country_code}</span>
          <span>{r.country_name}</span>
        </div>
      ),
    },
    { key: "region", header: "World Bank Region", render: (r) => r.region_name || "—" },
    {
      key: "ni",
      header: "Need Index & Tier",
      align: "right",
      render: (r) => (
        <div className="text-right">
          <div className="font-mono font-semibold">{r.need_index?.toFixed(2) ?? "N/A"}</div>
          <div className="text-[11px] text-[var(--p-muted)]">{r.dni_tier || ""}</div>
        </div>
      ),
    },
    {
      key: "align",
      header: "Alignment (0-100)",
      align: "right",
      render: (r) => (
        <div className="text-right">
          <div className="font-mono font-semibold">{r.aid_alignment_score?.toFixed(1) ?? "N/A"}</div>
          <div className="text-[11px] text-[var(--p-muted)]">{r.alignment_quadrant || ""}</div>
        </div>
      ),
    },
    {
      key: "aidpc",
      header: "Aid / Capita (USD)",
      align: "right",
      render: (r) => (r.aid_per_capita_usd !== null ? `$${r.aid_per_capita_usd.toFixed(4)}` : "N/A"),
    },
    {
      key: "disb",
      header: "Net Disb. (USD)",
      align: "right",
      render: (r) => formatCompactMoney(r.weighted_disbursement_usd, "USD"),
    },
    {
      key: "mis",
      header: "Mismatch Score",
      align: "right",
      render: (r) => (
        <span
          className={`font-mono font-semibold ${
            (r.mismatch_score || 0) >= 20
              ? "text-rose-600 dark:text-rose-400"
              : (r.mismatch_score || 0) <= -20
                ? "text-amber-600 dark:text-amber-400"
                : "text-emerald-700 dark:text-emerald-400"
          }`}
        >
          {r.mismatch_score !== null ? (r.mismatch_score > 0 ? `+${r.mismatch_score.toFixed(1)}` : r.mismatch_score.toFixed(1)) : "N/A"}
        </span>
      ),
    },
    { key: "cat", header: "Classification", render: (r) => <span className="text-xs">{r.mismatch_category}</span> },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3">
        <div className="text-[13px] text-[var(--p-ink)]">
          <strong>Analysis Scope:</strong>{" "}
          {scope === "multi_country_co_recipient"
            ? "184 Multi-Country Co-Recipients (excludes India IN anchor to avoid portfolio-scale distortion)"
            : "All 185 IATI Countries (including India IN portfolio anchor)"}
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
            All 185 Countries (Incl. IN)
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
        <KpiCard
          label="Mean Development Need Index"
          value={needData.summary.mean_need_index !== null ? `${needData.summary.mean_need_index.toFixed(2)} / 100` : "N/A"}
          subtitle={`${needData.summary.scored_countries} scored · Median ${needData.summary.median_need_index?.toFixed(2) ?? "N/A"}`}
          accent="blue"
        />
        <KpiCard
          label="FX-Converted Net Aid (USD)"
          value={formatCompactMoney(needData.summary.total_weighted_disbursement_usd, "USD")}
          subtitle={`Planned Budgets: ${formatCompactMoney(needData.summary.total_weighted_budget_usd, "USD")}`}
          accent="emerald"
        />
        <KpiCard
          label="Mean Aid Per Capita (USD)"
          value={`$${avgAidPc.toFixed(2)}`}
          subtitle="Weighted cumulative 2015–2026 USD disbursements / WDI population"
          accent="slate"
        />
        <KpiCard
          label="High Need / Low Aid Flags"
          value={`${highNeedLowAidCount} countries`}
          subtitle="Need Index >= 50 & Mismatch Score >= +20 within selected cohort"
          accent="rose"
        />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium text-[var(--p-ink)]">Top 12 Highest Measured Need Countries</h2>
          <p className="text-[12px] text-[var(--p-muted)] mb-2">
            Composite Need Index (0–100) vs. Allocation Intensity Score (0–100) across 15 WDI indicators
          </p>
          <PlotlyChart
            height={360}
            data={[
              {
                type: "bar",
                orientation: "h",
                name: "Need Index",
                y: topNeed.map((x) => `${x.country_code} · ${x.country_name}`),
                x: topNeed.map((x) => x.need_index || 0),
                marker: { color: "#9b2c2c" },
              },
              {
                type: "bar",
                orientation: "h",
                name: "Allocation Intensity",
                y: topNeed.map((x) => `${x.country_code} · ${x.country_name}`),
                x: topNeed.map((x) => x.allocation_intensity_score || 0),
                marker: { color: "#2f5e4e" },
              },
            ]}
            layout={{
              barmode: "group",
              margin: { l: 170, r: 20, t: 10, b: 36 },
              xaxis: { title: { text: "Score (0–100)" }, range: [0, 105] },
              yaxis: { automargin: true },
              legend: { orientation: "h", y: -0.15 },
            }}
          />
        </div>

        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium text-[var(--p-ink)]">Need vs. Allocation Quadrants &amp; WDI Formula</h2>
          <p className="text-[12px] text-[var(--p-muted)] mb-3">
            Cohort distribution and documented WDI weighting across 5 socioeconomic domains
          </p>
          <PlotlyChart
            height={220}
            data={[
              {
                type: "bar",
                x: Object.keys(mismatchData.category_counts),
                y: Object.values(mismatchData.category_counts),
                marker: { color: ["#2f5e4e", "#9b2c2c", "#b7791f", "#5a5955", "#8fa68e"] },
              },
            ]}
            layout={{
              margin: { l: 44, r: 16, t: 8, b: 64 },
              yaxis: { title: { text: "Countries" } },
            }}
          />
          {indMeta && (
            <div className="mt-3 text-[12px] text-[var(--p-muted)] space-y-1 border-t border-[var(--p-hairline)] pt-2.5">
              <div>
                <strong className="text-[var(--p-ink)]">Formula:</strong> {indMeta.formula.step_2_weighting}
              </div>
              <div>
                <strong className="text-[var(--p-ink)]">Regional Highest Average Need:</strong>{" "}
                {regions.slice(0, 3).map((r) => `${r.region_name} (${r.avg_need_index ?? "N/A"})`).join(" · ")}
              </div>
            </div>
          )}
        </div>
      </div>

      <section className="space-y-3">
        <h2 className="text-[15px] font-medium text-[var(--p-ink)]">Highest Positive Mismatch Countries (High Need / Lower Portfolio Aid)</h2>
        <DataTable columns={topCols} rows={mismatchData.items.slice(0, 15)} rowKey={(r) => r.country_code} />
      </section>

      <ProvenanceBanner provenance={needData.provenance} />
    </div>
  );
};
