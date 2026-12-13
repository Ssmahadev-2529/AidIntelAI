import React, { useEffect, useState } from "react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type { FundingGapItem, FundingGapsResponse } from "../types/api";
import { KpiCard } from "../components/KpiCard";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney, formatMoney, formatPct } from "../utils/format";

export const FundingGapPage: React.FC = () => {
  const { filters } = useFilters();
  const [data, setData] = useState<FundingGapsResponse | null>(null);
  const [sortBy, setSortBy] = useState<"abs_gap" | "positive_gap" | "negative_gap" | "utilization_desc">("abs_gap");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setPage(1);
  }, [filters, sortBy]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getFundingGaps(filters, sortBy, page, 25)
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
  }, [filters, sortBy, page]);

  if (loading) return <LoadingState label="Loading Funding Gap Investigation..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const cols: ColumnDef<FundingGapItem>[] = [
    { key: "id", header: "IATI Activity ID", render: (r) => <span className="font-mono text-xs">{r.iati_identifier}</span> },
    { key: "title", header: "Title", render: (r) => <span className="line-clamp-1 max-w-xs">{r.title_narrative || "—"}</span> },
    { key: "donor", header: "Donor", render: (r) => r.reporting_org_name || "—" },
    { key: "status", header: "Status", render: (r) => r.activity_status_name || "—" },
    { key: "cb", header: `Comp. Budget (${data.currency})`, align: "right", render: (r) => formatMoney(r.comparable_budget, data.currency) },
    { key: "cd", header: `Comp. Disb. (${data.currency})`, align: "right", render: (r) => formatMoney(r.comparable_disbursement, data.currency) },
    {
      key: "gap",
      header: "Funding Gap",
      align: "right",
      render: (r) => (
        <span className={r.funding_gap > 0 ? "text-amber-600 dark:text-amber-400 font-semibold" : "text-rose-600 dark:text-rose-400 font-semibold"}>
          {formatMoney(r.funding_gap, data.currency)}
        </span>
      ),
    },
    { key: "util", header: "Util. %", align: "right", render: (r) => formatPct(r.utilization_pct) },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard
          label="Comparable Activities"
          value={data.total_comparable.toLocaleString()}
          subtitle={`Window: ${data.comparable_window_used || "Outside 2015–2026"}`}
          accent="blue"
        />
        <KpiCard
          label="Comparable Net Gap"
          value={formatCompactMoney(data.comparable_funding_gap_sum, data.currency)}
          subtitle={`Budget ${formatCompactMoney(data.comparable_budget_sum, data.currency)} − Disb. ${formatCompactMoney(data.comparable_disbursement_sum, data.currency)}`}
          accent="amber"
        />
        <KpiCard
          label="Comparable Utilization"
          value={formatPct(data.comparable_utilization_pct)}
          subtitle="Budgeted comparable cohort only"
          accent="emerald"
        />
        <KpiCard
          label="Unbudgeted Cohort"
          value={data.total_unbudgeted.toLocaleString()}
          subtitle={`Excluded disb.: ${formatCompactMoney(data.unbudgeted_disbursement_sum, data.currency)}`}
          accent="rose"
        />
      </div>

      <div className="flex flex-wrap items-center gap-2 text-xs">
        <span className="font-semibold text-slate-600 dark:text-slate-300">Sort Comparable Activities By:</span>
        {(
          [
            ["abs_gap", "Largest |Gap|"],
            ["positive_gap", "Under-Disbursed (+Gap)"],
            ["negative_gap", "Over-Disbursed (-Gap)"],
            ["utilization_desc", "Highest Utilization %"],
          ] as const
        ).map(([val, label]) => (
          <button
            key={val}
            type="button"
            onClick={() => setSortBy(val)}
            className={`px-3 py-1.5 rounded-lg border font-medium ${
              sortBy === val
                ? "bg-blue-600 text-white border-blue-600"
                : "bg-white dark:bg-slate-900 border-slate-300 dark:border-slate-700"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      <DataTable
        columns={cols}
        rows={data.items}
        rowKey={(r) => `${r.iati_identifier}-${r.currency}`}
        page={data.page}
        totalPages={data.total_pages}
        totalItems={data.total_comparable}
        onPageChange={setPage}
      />

      {data.unusual_patterns.length > 0 && (
        <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 space-y-2">
          <h2 className="text-sm font-semibold">Flagged Unusual Financial Patterns ({data.currency})</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Statistical anomalies detected by the PySpark root-cause engine (extreme over-disbursement, deep under-utilization, or net negative reversals). Does not imply fraud or misuse without activity-level audit.
          </p>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-500">
                  <th className="py-2 pr-3">Pattern</th>
                  <th className="py-2 pr-3">Activity ID</th>
                  <th className="py-2 pr-3">Donor</th>
                  <th className="py-2 pr-3 text-right">Budget</th>
                  <th className="py-2 pr-3 text-right">Disbursement</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {data.unusual_patterns.slice(0, 15).map((u, idx) => (
                  <tr key={idx}>
                    <td className="py-2 pr-3 font-medium">{String(u.pattern_type || u.comparability_status || "Anomaly")}</td>
                    <td className="py-2 pr-3 font-mono">{String(u.iati_identifier || "—")}</td>
                    <td className="py-2 pr-3">{String(u.reporting_org_name || "—")}</td>
                    <td className="py-2 pr-3 text-right">{formatMoney(Number(u.aligned_budget_2015_2026 ?? u.comparable_budget ?? 0), data.currency)}</td>
                    <td className="py-2 pr-3 text-right">{formatMoney(Number(u.net_disbursement_2015_2026 ?? u.comparable_disbursement ?? 0), data.currency)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
