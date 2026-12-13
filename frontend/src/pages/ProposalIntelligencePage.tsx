import React, { useEffect, useState } from "react";
import { Download, FileText } from "lucide-react";
import { api, API_BASE } from "../services/api";
import type { DevCountryItem, ProposalIntelligenceResponse } from "../types/api";
import { KpiCard } from "../components/KpiCard";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ProvenanceBanner } from "../components/ProvenanceBanner";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney } from "../utils/format";

const SECTORS = [
  "Health & Reproductive Health",
  "Education & Skills",
  "Water Supply & Sanitation",
  "Energy & Physical Infrastructure",
  "Poverty, Social & Livelihoods",
  "Governance, Environment & Multi-Sector",
];

export const ProposalIntelligencePage: React.FC = () => {
  const [countries, setCountries] = useState<DevCountryItem[]>([]);
  const [countryCode, setCountryCode] = useState("IN");
  const [sectorDomain, setSectorDomain] = useState("Health & Reproductive Health");
  const [targetBudget, setTargetBudget] = useState(5_000_000);
  const [projectTitle, setProjectTitle] = useState("Primary Healthcare & Maternal Resilience Program");
  const [data, setData] = useState<ProposalIntelligenceResponse | null>(null);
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
      .getProposalAnalysis({
        country_code: countryCode,
        sector_domain: sectorDomain,
        target_budget_usd: targetBudget,
        project_title: projectTitle,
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
  }, [countryCode, sectorDomain, targetBudget, projectTitle]);

  const donorCols: ColumnDef<ProposalIntelligenceResponse["recommended_donors"][number]>[] = [
    { key: "name", header: "Donor Agency", render: (r) => <span className="font-medium">{r.reporting_org_name}</span> },
    {
      key: "fit",
      header: "Alignment Fit",
      align: "right",
      render: (r) => <span className="font-mono font-semibold text-[var(--p-accent)]">{r.alignment_fit_score}/100</span>,
    },
    { key: "acts", header: "Historical Projects", align: "right", render: (r) => r.historical_activities },
    { key: "med", header: "Median Award (USD)", align: "right", render: (r) => formatCompactMoney(r.median_activity_disb_usd, "USD") },
    { key: "tot", header: "Total Disbursed", align: "right", render: (r) => formatCompactMoney(r.total_disbursement_usd, "USD") },
    {
      key: "util",
      header: "Utilization",
      align: "right",
      render: (r) => (r.historical_utilization_pct !== null ? `${r.historical_utilization_pct}%` : "N/A"),
    },
    {
      key: "del",
      header: "Avg Start Delay",
      align: "right",
      render: (r) => (r.avg_start_delay_days !== null ? `${r.avg_start_delay_days}d` : "N/A"),
    },
  ];

  const exportUrl = (fmt: "md" | "pdf") =>
    `${API_BASE}/proposals/export?country_code=${encodeURIComponent(countryCode)}` +
    `&sector_domain=${encodeURIComponent(sectorDomain)}` +
    `&target_budget_usd=${encodeURIComponent(String(targetBudget))}` +
    `&project_title=${encodeURIComponent(projectTitle)}&format=${fmt}`;

  return (
    <div className="space-y-6">
      <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-[16px] font-medium text-[var(--p-ink)]">
              Donor-Aligned Proposal Intelligence Engine
            </h2>
            <p className="text-[12px] text-[var(--p-muted)]">
              Pairs country WDI need deficits with historical IATI donor award scale, delay risk, and PySpark Gold implementing partners.
            </p>
          </div>
          <div className="flex gap-2">
            <a
              href={exportUrl("md")}
              download
              className="ts-btn inline-flex items-center gap-1.5 px-3 py-1.5 rounded-[4px] border border-[var(--p-hairline-strong)] text-[12px]"
            >
              <Download className="w-3.5 h-3.5" /> Concept Brief (MD)
            </a>
            <a
              href={exportUrl("pdf")}
              download
              className="ts-btn inline-flex items-center gap-1.5 px-3 py-1.5 rounded-[4px] border border-[var(--p-accent)] text-[var(--p-accent)] text-[12px]"
            >
              <FileText className="w-3.5 h-3.5" /> Concept Brief (PDF)
            </a>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-3 text-[13px]">
          <label className="space-y-1 md:col-span-2">
            <span className="text-[var(--p-muted)] text-[12px]">Proposed Project Title</span>
            <input
              type="text"
              value={projectTitle}
              onChange={(e) => setProjectTitle(e.target.value)}
              className="w-full min-h-[38px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface-2)] text-[var(--p-ink)]"
            />
          </label>
          <label className="space-y-1">
            <span className="text-[var(--p-muted)] text-[12px]">Target Country</span>
            <select
              aria-label="Proposal target country"
              value={countryCode}
              onChange={(e) => setCountryCode(e.target.value)}
              className="w-full min-h-[38px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface-2)] text-[var(--p-ink)]"
            >
              {countries.map((c) => (
                <option key={c.country_code} value={c.country_code}>
                  {c.country_code} · {c.country_name}
                </option>
              ))}
            </select>
          </label>
          <label className="space-y-1">
            <span className="text-[var(--p-muted)] text-[12px]">Sector Domain</span>
            <select
              aria-label="Proposal sector domain"
              value={sectorDomain}
              onChange={(e) => setSectorDomain(e.target.value)}
              className="w-full min-h-[38px] px-2.5 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface-2)] text-[var(--p-ink)]"
            >
              {SECTORS.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </label>
        </div>

        <div className="flex items-center gap-3 text-[13px]">
          <label htmlFor="target-bud-input" className="text-[var(--p-muted)]">
            Target Award Size (USD):
          </label>
          <input
            id="target-bud-input"
            type="number"
            min={50000}
            step={250000}
            value={targetBudget}
            onChange={(e) => setTargetBudget(Math.max(50000, Number(e.target.value) || 1000000))}
            className="w-44 min-h-[36px] px-2.5 font-mono rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface-2)] text-[var(--p-ink)]"
          />
        </div>
      </div>

      {loading && <LoadingState label="Matching donor portfolios, delay risk, and WDI baselines..." />}
      {error && <ErrorState message={error} />}

      {data && !loading && (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
            <KpiCard
              label="Country Need Context"
              value={data.country_need_context.need_index !== null ? `${data.country_need_context.need_index} / 100` : "Insufficient"}
              subtitle={`Domain score: ${data.country_need_context.domain_need_score ?? "N/A"} · ${data.country_need_context.mismatch_category}`}
              accent="rose"
            />
            <KpiCard
              label="Top Aligned Donor"
              value={data.recommended_donors[0]?.reporting_org_name.slice(0, 24) || "None"}
              subtitle={data.recommended_donors[0] ? `Fit ${data.recommended_donors[0].alignment_fit_score}/100 · ${data.recommended_donors[0].historical_activities} projects` : undefined}
              accent="emerald"
            />
            <KpiCard
              label="Mobilization Delay Risk (>180d)"
              value={`${data.historical_delivery_risks.major_start_delay_pct_gt_180d}%`}
              subtitle={`Across ${data.historical_delivery_risks.sample_activities} historical benchmark projects`}
              accent="amber"
            />
            <KpiCard
              label="Unbudgeted Flow Rate"
              value={`${data.historical_delivery_risks.unbudgeted_tx_share_pct}%`}
              subtitle={data.historical_delivery_risks.match_scope}
              accent="slate"
            />
          </div>

          <section className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5 space-y-2 text-[13px]">
            <h3 className="text-[15px] font-medium text-[var(--p-ink)]">Draft Logical Framework &amp; Problem Narrative</h3>
            <p>{data.concept_brief.problem_statement}</p>
            <ul className="list-disc pl-5 text-[var(--p-muted)] space-y-1">
              {data.concept_brief.suggested_lfa_objectives.map((o, idx) => (
                <li key={idx}>{o}</li>
              ))}
            </ul>
            <p className="text-[12px] text-[var(--p-muted)] pt-1 border-t border-[var(--p-hairline)]">
              <strong>Delivery Risk Advisory:</strong> {data.historical_delivery_risks.guidance_note}
            </p>
          </section>

          <section className="space-y-2">
            <h3 className="text-[15px] font-medium text-[var(--p-ink)]">Ranked Historically Aligned Donors</h3>
            <DataTable columns={donorCols} rows={data.recommended_donors} rowKey={(r) => r.reporting_org_ref} />
          </section>

          {data.recommended_implementing_partners.length > 0 && (
            <section className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5 space-y-2">
              <h3 className="text-[15px] font-medium text-[var(--p-ink)]">
                Observed Implementing Partners (PySpark Gold Stakeholder Graph)
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-[12px]">
                {data.recommended_implementing_partners.map((p) => (
                  <div key={p.receiver_label} className="rounded p-3 bg-[var(--p-surface-2)] border border-[var(--p-hairline)]">
                    <div className="font-medium text-[var(--p-ink)] truncate" title={p.receiver_label}>{p.receiver_label}</div>
                    <div className="font-mono text-[var(--p-accent)] mt-1">
                      {formatCompactMoney(p.weighted_disbursement_usd, "USD")} ({p.activities} acts)
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}

          <ProvenanceBanner provenance={data.provenance} />
        </>
      )}
    </div>
  );
};
