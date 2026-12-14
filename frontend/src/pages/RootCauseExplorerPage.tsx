import React, { useEffect, useState } from "react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type { RootCausesResponse } from "../types/api";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney, formatMoney, formatPct } from "../utils/format";

export const RootCauseExplorerPage: React.FC = () => {
  const { filters } = useFilters();
  const [data, setData] = useState<RootCausesResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getRootCauses(filters.currency)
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
  }, [filters.currency]);

  if (loading) return <LoadingState label="Loading Root-Cause Evidence & Statistical Diagnostics..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  return (
    <div className="space-y-6">
      <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3 text-[13px] text-[var(--p-ink)]">
        <strong>Analytical Methodology &amp; Epistemic Guardrail:</strong> Findings reflect the audited{" "}
        <strong>{data.currency}</strong> cohort across the verified PySpark root-cause tables (updated dynamically by the
        Currency selector; sub-filtering by country/year is intentionally scoped on Overview, Map, Donors, and Gaps).
        Observed correlations and budget variances do not prove fraud or fund misuse.
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {data.findings.map((f) => {
          const isCorrelation = f.evidence_strength.toLowerCase().includes("correlation");
          return (
            <article
              key={f.id}
              className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-sm space-y-3"
            >
              <div className="flex items-start justify-between gap-2">
                <h2 className="text-sm font-bold text-slate-900 dark:text-white">{f.title}</h2>
                <span
                  className={`shrink-0 px-2 py-0.5 rounded-full text-[11px] font-semibold border ${
                    isCorrelation
                      ? "bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950 dark:text-amber-300 dark:border-amber-800"
                      : "bg-blue-50 text-blue-700 border-blue-200 dark:bg-blue-950 dark:text-blue-300 dark:border-blue-800"
                  }`}
                >
                  {f.evidence_strength}
                </span>
              </div>

              {f.relevant_amount !== null && (
                <div className="text-lg font-extrabold text-amber-600 dark:text-amber-400">
                  {formatCompactMoney(f.relevant_amount, f.currency)}
                </div>
              )}

              <dl className="space-y-2.5 text-[13px]">
                <div>
                  <dt className="font-medium text-[var(--p-muted)] text-[13px]">1. Identified pattern</dt>
                  <dd className="text-[var(--p-ink)] mt-0.5">{f.identified_pattern}</dd>
                </div>
                <div>
                  <dt className="font-medium text-[var(--p-muted)] text-[13px]">2. Supporting evidence</dt>
                  <dd className="text-[var(--p-ink)] mt-0.5">{f.supporting_evidence}</dd>
                </div>
                <div>
                  <dt className="font-medium text-[var(--p-muted)] text-[13px]">3. Scope / entities</dt>
                  <dd className="text-[var(--p-ink)] mt-0.5">{f.scope_entities}</dd>
                </div>
                <div>
                  <dt className="font-medium text-[var(--p-muted)] text-[13px]">4. Possible explanation</dt>
                  <dd className="text-[var(--p-ink)] mt-0.5">{f.possible_explanation}</dd>
                </div>
                <div>
                  <dt className="font-medium text-[var(--p-muted)] text-[13px]">5. Limitations</dt>
                  <dd className="text-[var(--p-muted)] mt-0.5 italic">{f.limitations}</dd>
                </div>
                {f.relevant_dataset && (
                  <div className="pt-2 border-t border-[var(--p-hairline)] space-y-1 text-[12px]">
                    <div><strong className="text-[var(--p-muted)]">Dataset:</strong> <span className="font-mono">{f.relevant_dataset}</span></div>
                    <div><strong className="text-[var(--p-muted)]">Impact:</strong> <span className="font-mono">{f.financial_impact}</span></div>
                    <div><strong className="text-[var(--p-muted)]">Next Investigation:</strong> {f.recommended_investigation}</div>
                  </div>
                )}
              </dl>
            </article>
          );
        })}
      </div>

      {/* Diagnostic Sub-Tables */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4">
          <h3 className="text-sm font-semibold mb-2">Schedule Delay Tiers vs. Utilization ({data.currency})</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-500">
                  <th className="py-1.5 pr-2">Schedule Tier</th>
                  <th className="py-1.5 pr-2 text-right">Acts</th>
                  <th className="py-1.5 pr-2 text-right">Aligned Budget</th>
                  <th className="py-1.5 text-right">Util. %</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {data.schedule_delays.map((r, i) => (
                  <tr key={i}>
                    <td className="py-1.5 pr-2 font-medium">{String(r.delay_bucket)}</td>
                    <td className="py-1.5 pr-2 text-right">{Number(r.comparable_activities ?? 0).toLocaleString()}</td>
                    <td className="py-1.5 pr-2 text-right">{formatCompactMoney(Number(r.aligned_budget_2015_2026 ?? 0), data.currency)}</td>
                    <td className="py-1.5 text-right">{formatPct(r.aggregate_utilization_pct)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4">
          <h3 className="text-sm font-semibold mb-2">Reporting-Period Horizon Mismatch (All Currencies)</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-500">
                  <th className="py-1.5 pr-2">Currency</th>
                  <th className="py-1.5 pr-2 text-right">Pre-2015 Budget</th>
                  <th className="py-1.5 pr-2 text-right">Post-2026 Budget</th>
                  <th className="py-1.5 text-right">% Outside 2015–2026</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {data.period_mismatch.map((r, i) => (
                  <tr key={i}>
                    <td className="py-1.5 pr-2 font-bold">{String(r.currency)}</td>
                    <td className="py-1.5 pr-2 text-right">{formatCompactMoney(Number(r.pre_2015_budget ?? 0), String(r.currency))}</td>
                    <td className="py-1.5 pr-2 text-right">{formatCompactMoney(Number(r.post_2026_budget ?? 0), String(r.currency))}</td>
                    <td className="py-1.5 text-right">{formatPct(r.pct_budget_outside_tx_window)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4">
          <h3 className="text-sm font-semibold mb-2">Top Donors with Unbudgeted Disbursements ({data.currency})</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-500">
                  <th className="py-1.5 pr-2">Reporting Org</th>
                  <th className="py-1.5 pr-2 text-right">Acts</th>
                  <th className="py-1.5 text-right">Unbudgeted Disb.</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {data.unbudgeted_donors.slice(0, 10).map((r, i) => (
                  <tr key={i}>
                    <td className="py-1.5 pr-2 font-medium">{String(r.reporting_org_name || r.reporting_org_ref || "—")}</td>
                    <td className="py-1.5 pr-2 text-right">{Number(r.activity_count ?? 0).toLocaleString()}</td>
                    <td className="py-1.5 text-right">{formatCompactMoney(Number(r.net_disbursement_2015_2026 ?? 0), data.currency)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4">
          <h3 className="text-sm font-semibold mb-2">Negative Accounting Reversals by Donor ({data.currency})</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-500">
                  <th className="py-1.5 pr-2">Reporting Org</th>
                  <th className="py-1.5 pr-2 text-right">Rev. Tx</th>
                  <th className="py-1.5 pr-2 text-right">Reversal Amount</th>
                  <th className="py-1.5 text-right">% of Gross</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {data.reversals_by_donor.slice(0, 10).map((r, i) => (
                  <tr key={i}>
                    <td className="py-1.5 pr-2 font-medium">{String(r.reporting_org_name || r.reporting_org_ref || "—")}</td>
                    <td className="py-1.5 pr-2 text-right">{Number(r.reversal_tx_count ?? 0).toLocaleString()}</td>
                    <td className="py-1.5 pr-2 text-right">{formatMoney(Number(r.reversal_amount ?? 0), data.currency)}</td>
                    <td className="py-1.5 text-right">{formatPct(r.reversal_pct_of_gross)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};
