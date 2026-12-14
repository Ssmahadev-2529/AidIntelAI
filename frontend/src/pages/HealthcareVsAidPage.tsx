import React, { useEffect, useState } from "react";
import { Download } from "lucide-react";
import { api, API_BASE } from "../services/api";
import type { HealthAidResponse } from "../types/api";
import { KpiCard } from "../components/KpiCard";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ProvenanceBanner } from "../components/ProvenanceBanner";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney } from "../utils/format";

export const HealthcareVsAidPage: React.FC = () => {
  const [scope, setScope] = useState<"multi_country_co_recipient" | "all_countries">("multi_country_co_recipient");
  const [data, setData] = useState<HealthAidResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getHealthAid({ scope })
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
  }, [scope]);

  if (loading) return <LoadingState label="Analyzing 6 World Bank healthcare indicators vs Health Aid..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const validScatter = data.items.filter((r) => r.health_need_score !== null);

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
    {
      key: "hns",
      header: "Health Need",
      align: "right",
      render: (r) => <span className="font-mono font-semibold">{r.health_need_score?.toFixed(1) ?? "N/A"}</span>,
    },
    {
      key: "imr",
      header: "Infant Mort/1k",
      align: "right",
      render: (r) => (r.infant_mortality_per_1k !== null ? `${Number(r.infant_mortality_per_1k).toFixed(1)}` : "—"),
    },
    {
      key: "mmr",
      header: "Maternal/100k",
      align: "right",
      render: (r) => (r.maternal_mortality_per_100k !== null ? `${Math.round(Number(r.maternal_mortality_per_100k))}` : "—"),
    },
    {
      key: "chex",
      header: "Health Exp % GDP",
      align: "right",
      render: (r) => (r.health_exp_pct_gdp !== null ? `${Number(r.health_exp_pct_gdp).toFixed(1)}%` : "—"),
    },
    {
      key: "phys",
      header: "Physicians/1k",
      align: "right",
      render: (r) => (r.physicians_per_1k !== null ? `${Number(r.physicians_per_1k).toFixed(2)}` : "—"),
    },
    {
      key: "hle",
      header: "Life Exp.",
      align: "right",
      render: (r) => (r.life_expectancy_yrs !== null ? `${Number(r.life_expectancy_yrs).toFixed(1)}y` : "—"),
    },
    {
      key: "haid",
      header: "Health Disb. (USD)",
      align: "right",
      render: (r) => formatCompactMoney(Number(r.health_disbursement_usd || 0), "USD"),
    },
    {
      key: "flag",
      header: "Status",
      render: (r) =>
        r.investigation_flag ? (
          <span className="text-[11px] font-semibold text-rose-600 dark:text-rose-400">Investigate Gap</span>
        ) : (
          <span className="text-[11px] text-[var(--p-muted)]">{r.alignment_quadrant}</span>
        ),
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3 text-[13px]">
        <div className="text-[var(--p-ink)]">
          <strong>Observational Healthcare Guardrail:</strong> {data.non_causal_note}
        </div>
        <div className="flex items-center gap-2">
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
          <a
            href={`${API_BASE}/development/health-aid/export?scope=${scope}&format=csv`}
            download
            className="ts-btn inline-flex items-center gap-1 min-h-[36px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] text-[12px]"
          >
            <Download className="w-3.5 h-3.5" /> CSV
          </a>
          <a
            href={`${API_BASE}/development/health-aid/export?scope=${scope}&format=pdf`}
            download
            className="ts-btn inline-flex items-center gap-1 min-h-[36px] px-2.5 rounded-[4px] border border-[var(--p-accent)] text-[var(--p-accent)] text-[12px]"
          >
            <Download className="w-3.5 h-3.5" /> PDF
          </a>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
        <KpiCard
          label="Health-Sector FX Disbursed"
          value={formatCompactMoney(data.summary.total_health_disbursement_usd, "USD")}
          subtitle="OECD DAC 120-130 Health & Reproductive sectors"
          accent="emerald"
        />
        <KpiCard
          label="High Health Need Countries"
          value={`${data.summary.high_health_need_count}`}
          subtitle={`Mean Health Need Index: ${data.summary.mean_health_need_score ?? "N/A"} / 100`}
          accent="amber"
        />
        <KpiCard
          label="Flagged for Health Aid Review"
          value={`${data.summary.countries_flagged_for_investigation} countries`}
          subtitle="Health Need >= 60 & DAC Health Disb < $500k"
          accent="rose"
        />
        <KpiCard
          label="World Bank Health Metrics"
          value={`${data.health_correlations.length} indicators`}
          subtitle="Mortality, MMR, Exp% GDP, Life Exp, Physicians"
          accent="slate"
        />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium text-[var(--p-ink)]">
            Health Deficiency Score vs. DAC Health Aid Disbursed
          </h2>
          <PlotlyChart
            height={340}
            data={[
              {
                type: "scatter",
                mode: "markers",
                name: "Countries",
                x: validScatter.map((r) => r.health_need_score),
                y: validScatter.map((r) => Math.log1p(Math.max(0, Number(r.health_disbursement_usd || 0)))),
                text: validScatter.map(
                  (r) =>
                    `${r.country_code} · ${r.country_name} | Health Need ${r.health_need_score} | Health Disb ${formatCompactMoney(Number(r.health_disbursement_usd || 0), "USD")}`
                ),
                marker: {
                  color: validScatter.map((r) => (r.investigation_flag ? "#9b2c2c" : "#2f5e4e")),
                  size: 9,
                  opacity: 0.8,
                },
              },
            ]}
            layout={{
              margin: { l: 56, r: 16, t: 12, b: 48 },
              xaxis: { title: { text: "Composite Health Need Score (0–100)" } },
              yaxis: { title: { text: "log1p(Health Sector Disbursed USD)" } },
            }}
          />
        </div>

        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium text-[var(--p-ink)]">
            Spearman Correlation: WDI Health Indicators vs. Aid Intensity
          </h2>
          <PlotlyChart
            height={340}
            data={[
              {
                type: "bar",
                name: "vs Total Aid/Cap",
                x: data.health_correlations.map((c) => c.indicator_code),
                y: data.health_correlations.map((c) => c.spearman_vs_total_aid_pc),
                marker: { color: "#5a5955" },
              },
              {
                type: "bar",
                name: "vs DAC Health Aid/Cap",
                x: data.health_correlations.map((c) => c.indicator_code),
                y: data.health_correlations.map((c) => c.spearman_vs_health_aid_pc),
                marker: { color: "#2f5e4e" },
              },
            ]}
            layout={{
              barmode: "group",
              margin: { l: 48, r: 16, t: 12, b: 80 },
              yaxis: { title: { text: "Spearman rho" }, range: [-0.8, 0.8] },
            }}
          />
        </div>
      </div>

      <section className="space-y-3">
        <h2 className="text-[15px] font-medium text-[var(--p-ink)]">
          Country Healthcare Deficiencies &amp; Health Aid Allocation Matrix
        </h2>
        <DataTable columns={cols} rows={data.items} rowKey={(r) => String(r.country_code)} />
      </section>

      <ProvenanceBanner provenance={data.provenance} />
    </div>
  );
};
