import React, { useEffect, useState } from "react";
import { api } from "../services/api";
import type { DevSectorAnalysisResponse } from "../types/api";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ProvenanceBanner } from "../components/ProvenanceBanner";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney } from "../utils/format";

export const DevSectorMismatchPage: React.FC = () => {
  const [scope, setScope] = useState<"multi_country_co_recipient" | "all_countries">("multi_country_co_recipient");
  const [selectedDomain, setSelectedDomain] = useState<string>("");
  const [data, setData] = useState<DevSectorAnalysisResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getDevSectorAnalysis({ scope, sector_domain: selectedDomain || undefined })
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
  }, [scope, selectedDomain]);

  if (loading) return <LoadingState label="Aligning OECD DAC sectors with WDI domain need indicators..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const domCols: ColumnDef<DevSectorAnalysisResponse["domain_summaries"][number]>[] = [
    { key: "dom", header: "Sector Domain (DAC -> WDI Paired)", render: (r) => <span className="font-medium">{r.sector_domain}</span> },
    { key: "ctry", header: "Countries", align: "right", render: (r) => r.countries_receiving_aid },
    { key: "bud", header: "Budget (USD)", align: "right", render: (r) => formatCompactMoney(r.total_budget_usd, "USD") },
    { key: "disb", header: "Net Disb. (USD)", align: "right", render: (r) => formatCompactMoney(r.total_disbursement_usd, "USD") },
    {
      key: "need",
      header: "Avg Domain Need",
      align: "right",
      render: (r) => (r.avg_domain_need_score !== null ? `${r.avg_domain_need_score.toFixed(2)}` : "N/A"),
    },
    {
      key: "rho",
      header: "Spearman Need vs Aid/Cap",
      align: "right",
      render: (r) => (
        <span className="font-mono">
          {r.spearman_need_vs_aid_pc !== null ? `${r.spearman_need_vs_aid_pc.toFixed(3)} (p=${r.spearman_p_value})` : "N/A"}
        </span>
      ),
    },
    {
      key: "top",
      header: "High-Need / Lowest Aid Countries",
      render: (r) => <span className="font-mono text-xs">{r.top_underserved_country_codes.join(", ") || "—"}</span>,
    },
  ];

  const gapCols: ColumnDef<Record<string, any>>[] = [
    { key: "cc", header: "Country", render: (r) => `${r.country_code} · ${r.country_name || r.country_code}` },
    { key: "sec", header: "Sector Domain", render: (r) => r.sector_domain },
    { key: "dn", header: "Domain Need (0–100)", align: "right", render: (r) => r.domain_need_score?.toFixed(2) ?? "N/A" },
    { key: "spc", header: "Sector Aid/Cap (USD)", align: "right", render: (r) => r.sector_aid_per_capita_usd !== null ? `$${Number(r.sector_aid_per_capita_usd).toFixed(4)}` : "N/A" },
    { key: "disb", header: "Sector Disb. (USD)", align: "right", render: (r) => formatCompactMoney(r.sector_disbursement_usd, "USD") },
    { key: "shr", header: "Share of Country Aid", align: "right", render: (r) => r.sector_share_of_country_pct !== null ? `${r.sector_share_of_country_pct}%` : "N/A" },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3">
        <div className="flex flex-wrap items-center gap-2 text-[13px]">
          <span className="font-medium text-[var(--p-muted)]">Filter Domain:</span>
          <select
            aria-label="Sector domain filter"
            value={selectedDomain}
            onChange={(e) => setSelectedDomain(e.target.value)}
            className="min-h-[36px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
          >
            <option value="">All Sector Domains</option>
            {data.domain_summaries.map((d) => (
              <option key={d.sector_domain} value={d.sector_domain}>
                {d.sector_domain}
              </option>
            ))}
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
            All Countries (Incl. IN)
          </button>
        </div>
      </div>

      <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
        <h2 className="text-[15px] font-medium text-[var(--p-ink)]">Sector Allocation (USD) vs. Paired WDI Domain Need</h2>
        <p className="text-[12px] text-[var(--p-muted)] mb-2">
          Compares Health, Education, WASH Water, Energy Infrastructure, and Poverty/Livelihoods disbursements against WDI domain deficits
        </p>
        <PlotlyChart
          height={340}
          data={[
            {
              type: "bar",
              name: "Net Disbursement (USD)",
              x: data.domain_summaries.map((d) => d.sector_domain),
              y: data.domain_summaries.map((d) => d.total_disbursement_usd),
              marker: { color: "#2f5e4e" },
            },
            {
              type: "bar",
              name: "Planned Budget (USD)",
              x: data.domain_summaries.map((d) => d.sector_domain),
              y: data.domain_summaries.map((d) => d.total_budget_usd),
              marker: { color: "#8fa68e" },
            },
          ]}
          layout={{
            barmode: "group",
            margin: { l: 64, r: 20, t: 12, b: 84 },
            yaxis: { title: { text: "USD (FX-Converted)" } },
            legend: { orientation: "h", y: -0.28 },
          }}
        />
      </div>

      <section className="space-y-3">
        <h2 className="text-[15px] font-medium text-[var(--p-ink)]">Sector Domain Need vs. Allocation Summary</h2>
        <DataTable columns={domCols} rows={data.domain_summaries} rowKey={(r) => r.sector_domain} />
      </section>

      <section className="space-y-3">
        <h2 className="text-[15px] font-medium text-[var(--p-ink)]">High Domain Need / Low Sectoral Aid Pairs</h2>
        <DataTable columns={gapCols} rows={data.country_sector_gaps.slice(0, 20)} rowKey={(r, i) => `${r.country_code}-${r.sector_domain}-${i}`} />
      </section>

      <ProvenanceBanner provenance={data.provenance} />
    </div>
  );
};
