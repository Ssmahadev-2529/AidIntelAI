import React, { useEffect, useState } from "react";
import { Download } from "lucide-react";
import { api, API_BASE } from "../services/api";
import type { PovertyAidResponse } from "../types/api";
import { KpiCard } from "../components/KpiCard";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ProvenanceBanner } from "../components/ProvenanceBanner";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney } from "../utils/format";

export const PovertyVsAidPage: React.FC = () => {
  const [scope, setScope] = useState<"multi_country_co_recipient" | "all_countries">("multi_country_co_recipient");
  const [region, setRegion] = useState("");
  const [incomeLevel, setIncomeLevel] = useState("");
  const [data, setData] = useState<PovertyAidResponse | null>(null);
  const [allRegions, setAllRegions] = useState<string[]>([]);
  const [allIncomes, setAllIncomes] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getPovertyAid({
        scope,
        region: region || undefined,
        income_level: incomeLevel || undefined,
      })
      .then((res) => {
        if (!cancelled) {
          setData(res);
          const nextRegions = Array.from(new Set(res.items.map((x) => x.region_name).filter(Boolean))) as string[];
          const nextIncomes = Array.from(new Set(res.items.map((x) => x.income_level_name).filter(Boolean))) as string[];
          setAllRegions((prev) => Array.from(new Set([...prev, ...nextRegions])).sort());
          setAllIncomes((prev) => Array.from(new Set([...prev, ...nextIncomes])).sort());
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
  }, [scope, region, incomeLevel]);

  if (loading) return <LoadingState label="Analyzing World Bank poverty, GNI/capita, and aid alignment..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const povItems = data.items.filter((r) => r.poverty_headcount_pct != null && r.aid_per_capita_usd != null);
  const exportHref = (fmt: "csv" | "pdf") =>
    `${API_BASE}/development/poverty-aid/export?scope=${scope}&format=${fmt}` +
    (region ? `&region=${encodeURIComponent(region)}` : "") +
    (incomeLevel ? `&income_level=${encodeURIComponent(incomeLevel)}` : "");

  const regions = allRegions;
  const incomes = allIncomes;

  const cols: ColumnDef<Record<string, any>>[] = [
    {
      key: "c",
      header: "Recipient Country",
      render: (r) => (
        <div>
          <span className="font-mono font-semibold text-[var(--p-accent)] mr-1.5">{r.country_code}</span>
          <span>{r.country_name}</span>
        </div>
      ),
    },
    { key: "inc", header: "Income Group", render: (r) => r.income_level_name || "—" },
    {
      key: "pov",
      header: "Poverty $2.15/day",
      align: "right",
      render: (r) => (r.poverty_headcount_pct != null ? `${Number(r.poverty_headcount_pct).toFixed(1)}%` : "N/A"),
    },
    {
      key: "gdp",
      header: "GDP / Cap",
      align: "right",
      render: (r) => (r.gdp_per_capita_usd != null ? `$${Number(r.gdp_per_capita_usd).toLocaleString()}` : "N/A"),
    },
    {
      key: "gni",
      header: "GNI / Cap (Atlas)",
      align: "right",
      render: (r) => (r.gni_per_capita_usd != null ? `$${Number(r.gni_per_capita_usd).toLocaleString()}` : "N/A"),
    },
    {
      key: "aidpc",
      header: "Aid / Capita (USD)",
      align: "right",
      render: (r) => (r.aid_per_capita_usd != null ? `$${Number(r.aid_per_capita_usd).toFixed(4)}` : "N/A"),
    },
    {
      key: "disb",
      header: "Net Aid (USD)",
      align: "right",
      render: (r) => formatCompactMoney(Number(r.weighted_disbursement_usd || 0), "USD"),
    },
    {
      key: "align",
      header: "Alignment Score",
      align: "right",
      render: (r) => (
        <span className="font-mono font-semibold">
          {r.aid_alignment_score != null ? `${Number(r.aid_alignment_score).toFixed(1)}` : "N/A"}
        </span>
      ),
    },
    {
      key: "tier",
      header: "Adequacy Tier",
      render: (r) => <span className="text-[12px]">{r.funding_adequacy_tier}</span>,
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3 text-[13px]">
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setScope("multi_country_co_recipient")}
            className={`ts-btn min-h-[36px] px-3 rounded-[4px] border font-medium ${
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
            className={`ts-btn min-h-[36px] px-3 rounded-[4px] border font-medium ${
              scope === "all_countries"
                ? "bg-[var(--p-accent)] text-[var(--p-accent-ink)] border-[var(--p-accent)]"
                : "border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
            }`}
          >
            All 185 Countries
          </button>
          <select
            aria-label="Poverty region filter"
            value={region}
            onChange={(e) => setRegion(e.target.value)}
            className="min-h-[36px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface-2)] text-[var(--p-ink)]"
          >
            <option value="">All Regions</option>
            {regions.map((rg) => (
              <option key={rg} value={rg}>
                {rg}
              </option>
            ))}
          </select>
          <select
            aria-label="Poverty income filter"
            value={incomeLevel}
            onChange={(e) => setIncomeLevel(e.target.value)}
            className="min-h-[36px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface-2)] text-[var(--p-ink)]"
          >
            <option value="">All Income Groups</option>
            {incomes.map((inc) => (
              <option key={inc} value={inc}>
                {inc}
              </option>
            ))}
          </select>
        </div>

        <div className="flex items-center gap-2">
          <a
            href={exportHref("csv")}
            download
            className="ts-btn inline-flex items-center gap-1.5 min-h-[36px] px-3 rounded-[4px] border border-[var(--p-hairline-strong)] text-[12px]"
          >
            <Download className="w-3.5 h-3.5" /> CSV
          </a>
          <a
            href={exportHref("pdf")}
            download
            className="ts-btn inline-flex items-center gap-1.5 min-h-[36px] px-3 rounded-[4px] border border-[var(--p-accent)] text-[var(--p-accent)] text-[12px]"
          >
            <Download className="w-3.5 h-3.5" /> PDF Report
          </a>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
        <KpiCard
          label="Poverty Data Coverage"
          value={`${data.summary.countries_with_poverty_data} / ${data.summary.countries_analyzed}`}
          subtitle={`Mean $2.15/day headcount: ${data.summary.mean_poverty_headcount_pct ?? "N/A"}%`}
          accent="slate"
        />
        <KpiCard
          label="High Poverty + Low Aid"
          value={`${data.summary.high_poverty_low_aid_count} countries`}
          subtitle="Poverty >= 20% & Mismatch Quadrant Under-Funded"
          accent="rose"
        />
        <KpiCard
          label="Low Poverty + High Aid"
          value={`${data.summary.low_poverty_high_aid_count} countries`}
          subtitle="Poverty < 10% & Disproportionate Per-Capita Share"
          accent="amber"
        />
        <KpiCard
          label="Spearman Poverty vs Aid/Cap"
          value={data.correlations.spearman_poverty_vs_aid_pc !== undefined ? `${data.correlations.spearman_poverty_vs_aid_pc}` : "N/A"}
          subtitle={data.correlations.spearman_p_value !== undefined ? `p=${data.correlations.spearman_p_value} · n=${data.correlations.sample_n}` : undefined}
          accent="emerald"
        />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium text-[var(--p-ink)]">Poverty Headcount (%) vs. log1p(Aid per Capita USD)</h2>
          <p className="text-[12px] text-[var(--p-muted)] mb-2">
            Compares World Bank $2.15/day poverty severity against weighted IATI net disbursements per person.
          </p>
          <PlotlyChart
            height={340}
            data={[
              {
                type: "scatter",
                mode: "markers",
                name: "Countries",
                x: povItems.map((r) => r.poverty_headcount_pct),
                y: povItems.map((r) => Math.log1p(Math.max(0, Number(r.aid_per_capita_usd || 0)))),
                text: povItems.map(
                  (r) =>
                    `${r.country_code} · ${r.country_name} | Poverty ${r.poverty_headcount_pct}% | $${Number(r.aid_per_capita_usd).toFixed(4)}/cap | ${r.alignment_quadrant}`
                ),
                marker: {
                  color: povItems.map((r) =>
                    r.alignment_quadrant === "High need + low funding"
                      ? "#9b2c2c"
                      : r.alignment_quadrant === "Low need + high funding"
                        ? "#b7791f"
                        : "#2f5e4e"
                  ),
                  size: 9,
                  opacity: 0.8,
                },
              },
            ]}
            layout={{
              margin: { l: 56, r: 16, t: 12, b: 48 },
              xaxis: { title: { text: "Poverty Headcount $2.15/day (%)" } },
              yaxis: { title: { text: "log1p(Aid per Capita USD)" } },
            }}
          />
        </div>

        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium text-[var(--p-ink)]">Funding Adequacy Distribution</h2>
          <p className="text-[12px] text-[var(--p-muted)] mb-2">
            Classification by Development Need Index minus Allocation Intensity gap (high poverty cohort vs balanced peers).
          </p>
          <PlotlyChart
            height={340}
            data={[
              {
                type: "bar",
                x: Object.keys(data.summary.adequacy_breakdown),
                y: Object.values(data.summary.adequacy_breakdown),
                marker: { color: ["#2f5e4e", "#b7791f", "#9b2c2c", "#5a5955", "#8fa68e"] },
              },
            ]}
            layout={{
              margin: { l: 48, r: 16, t: 12, b: 84 },
              yaxis: { title: { text: "Countries" } },
            }}
          />
        </div>
      </div>

      <section className="space-y-3">
        <h2 className="text-[15px] font-medium text-[var(--p-ink)]">
          Country Poverty Severity, GNI/GDP Income, and Aid Alignment Ranking
        </h2>
        <DataTable columns={cols} rows={data.items} rowKey={(r) => String(r.country_code)} />
      </section>

      <ProvenanceBanner provenance={data.provenance} />
    </div>
  );
};
