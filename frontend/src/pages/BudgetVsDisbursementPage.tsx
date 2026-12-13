import React, { useEffect, useState } from "react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type { BudgetRecordItem, DisbursementRecordItem, PaginatedResponse, YearlyTrendItem } from "../types/api";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatMoney, formatPct } from "../utils/format";

export const BudgetVsDisbursementPage: React.FC = () => {
  const { filters } = useFilters();
  const [trends, setTrends] = useState<YearlyTrendItem[]>([]);
  const [budgets, setBudgets] = useState<PaginatedResponse<BudgetRecordItem> | null>(null);
  const [disbs, setDisbs] = useState<PaginatedResponse<DisbursementRecordItem> | null>(null);
  const [tab, setTab] = useState<"budgets" | "disbursements">("budgets");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setPage(1);
  }, [filters, tab]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    Promise.all([
      api.getYearlyTrends(filters),
      tab === "budgets" ? api.getBudgets(filters, page, 20) : Promise.resolve(null),
      tab === "disbursements" ? api.getDisbursements(filters, page, 20) : Promise.resolve(null),
    ])
      .then(([tr, b, d]) => {
        if (!cancelled) {
          setTrends(tr);
          if (b) setBudgets(b);
          if (d) setDisbs(d);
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
  }, [filters, tab, page]);

  if (loading) return <LoadingState label="Loading Budget vs. Disbursement analytics..." />;
  if (error) return <ErrorState message={error} />;

  const budgetCols: ColumnDef<BudgetRecordItem>[] = [
    { key: "id", header: "IATI Activity ID", render: (r) => <span className="font-mono text-xs">{r.iati_identifier}</span> },
    { key: "title", header: "Title", render: (r) => <span className="line-clamp-1 max-w-xs">{r.title_narrative || "—"}</span> },
    { key: "donor", header: "Donor", render: (r) => r.reporting_org_name || "—" },
    { key: "sel", header: `Selected Window (${filters.currency})`, align: "right", render: (r) => formatMoney(r.effective_budget_selected_window, r.currency) },
    { key: "orig", header: "Orig. 2015–2026", align: "right", render: (r) => formatMoney(r.original_budget_2015_2026) },
    { key: "rev", header: "Rev. 2015–2026", align: "right", render: (r) => formatMoney(r.revised_budget_2015_2026) },
  ];

  const disbCols: ColumnDef<DisbursementRecordItem>[] = [
    { key: "id", header: "IATI Activity ID", render: (r) => <span className="font-mono text-xs">{r.iati_identifier}</span> },
    { key: "title", header: "Title", render: (r) => <span className="line-clamp-1 max-w-xs">{r.title_narrative || "—"}</span> },
    { key: "donor", header: "Donor", render: (r) => r.reporting_org_name || "—" },
    { key: "tx", header: "Tx / Rev", align: "right", render: (r) => `${r.tx_count} / ${r.reversal_count}` },
    { key: "gross", header: `Gross Disb. (${filters.currency})`, align: "right", render: (r) => formatMoney(r.gross_disbursement, r.currency) },
    { key: "net", header: `Net Disb. (${filters.currency})`, align: "right", render: (r) => formatMoney(r.net_disbursement, r.currency) },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm">
          <h2 className="text-sm font-semibold mb-1">Original vs. Revised vs. Effective Budget ({filters.currency})</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-2">
            Effective budget prioritizes Revised (type 2) over Original (type 1) per activity-period.
          </p>
          <PlotlyChart
            data={[
              { x: trends.map((t) => t.year), y: trends.map((t) => t.original_budget), name: "Original", type: "bar", marker: { color: "#9a9b96" } },
              { x: trends.map((t) => t.year), y: trends.map((t) => t.revised_budget), name: "Revised", type: "bar", marker: { color: "#b7791f" } },
              { x: trends.map((t) => t.year), y: trends.map((t) => t.effective_budget), name: "Effective", type: "scatter", mode: "lines+markers", line: { color: "#2f5e4e", width: 2.5 } },
            ]}
            layout={{ barmode: "group", yaxis: { title: { text: filters.currency } } }}
          />
        </div>

        <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm">
          <h2 className="text-sm font-semibold mb-1">Net Disbursements &amp; YoY Growth ({filters.currency})</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-2">
            Yearly net disbursement with gross vs. negative reversal visibility.
          </p>
          <PlotlyChart
            data={[
              { x: trends.map((t) => t.year), y: trends.map((t) => t.gross_disbursement), name: "Gross Disb.", type: "bar", marker: { color: "#2f5e4e" } },
              { x: trends.map((t) => t.year), y: trends.map((t) => t.reversal_amount), name: "Reversals (abs)", type: "bar", marker: { color: "#9b2c2c" } },
            ]}
            layout={{ barmode: "stack", yaxis: { title: { text: filters.currency } } }}
          />
        </div>
      </div>

      <div className="flex items-center gap-2">
        <button
          type="button"
          onClick={() => setTab("budgets")}
          className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold border ${
            tab === "budgets"
              ? "bg-blue-600 text-white border-blue-600"
              : "bg-white dark:bg-slate-900 border-slate-300 dark:border-slate-700"
          }`}
        >
          Activity Budget Records
        </button>
        <button
          type="button"
          onClick={() => setTab("disbursements")}
          className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold border ${
            tab === "disbursements"
              ? "bg-emerald-600 text-white border-emerald-600"
              : "bg-white dark:bg-slate-900 border-slate-300 dark:border-slate-700"
          }`}
        >
          Activity Disbursement Records
        </button>
        <span className="text-xs text-slate-500 ml-2">
          Latest YoY Disb. Change: {trends.length ? formatPct(trends[trends.length - 1].yoy_disbursement_change_pct) : "N/A"}
        </span>
      </div>

      {tab === "budgets" && budgets && (
        <DataTable
          columns={budgetCols}
          rows={budgets.items}
          rowKey={(r) => `${r.iati_identifier}-${r.currency}`}
          page={budgets.page}
          totalPages={budgets.total_pages}
          totalItems={budgets.total}
          onPageChange={setPage}
        />
      )}

      {tab === "disbursements" && disbs && (
        <DataTable
          columns={disbCols}
          rows={disbs.items}
          rowKey={(r) => `${r.iati_identifier}-${r.currency}`}
          page={disbs.page}
          totalPages={disbs.total_pages}
          totalItems={disbs.total}
          onPageChange={setPage}
        />
      )}
    </div>
  );
};
