import React, { useEffect, useState } from "react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type { DonorItem, PaginatedResponse } from "../types/api";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatMoney, formatPct } from "../utils/format";

export const DonorIntelligencePage: React.FC = () => {
  const { filters, setDonor } = useFilters();
  const [data, setData] = useState<PaginatedResponse<DonorItem> | null>(null);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setPage(1);
  }, [filters]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getDonors(filters, page, 25)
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
  }, [filters, page]);

  if (loading) return <LoadingState label="Loading Donor Intelligence..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const top12 = [...data.items].slice(0, 12).reverse();

  const cols: ColumnDef<DonorItem>[] = [
    {
      key: "name",
      header: "Reporting Organization",
      render: (r) => (
        <button
          type="button"
          onClick={() => setDonor(r.reporting_org_ref)}
          className="text-left font-medium text-blue-600 dark:text-blue-400 hover:underline"
        >
          <div>{r.reporting_org_name}</div>
          <div className="text-[11px] text-slate-400 font-mono">{r.reporting_org_ref}</div>
        </button>
      ),
    },
    { key: "acts", header: "Activities", align: "right", render: (r) => r.activity_count.toLocaleString() },
    { key: "eb", header: `Effective Budget (${filters.currency})`, align: "right", render: (r) => formatMoney(r.effective_budget, filters.currency) },
    { key: "nd", header: `Net Disb. (${filters.currency})`, align: "right", render: (r) => formatMoney(r.net_disbursement, filters.currency) },
    { key: "rev", header: "Reversals", align: "right", render: (r) => `${r.reversal_count} (${formatMoney(r.reversal_amount)})` },
    { key: "util", header: "Comparable Util. %", align: "right", render: (r) => formatPct(r.utilization_pct) },
  ];

  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm">
        <h2 className="text-sm font-semibold mb-1">Top Reporting Organizations ({filters.currency})</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mb-2">
          Click any organization name in the table below to apply a global donor filter.
        </p>
        <PlotlyChart
          height={430}
          data={[
            {
              y: top12.map((d) => (d.reporting_org_name.length > 34 ? d.reporting_org_name.slice(0, 34) + "…" : d.reporting_org_name)),
              x: top12.map((d) => d.effective_budget),
              name: "Effective Budget",
              type: "bar",
              orientation: "h",
              marker: { color: "#5a5955" },
            },
            {
              y: top12.map((d) => (d.reporting_org_name.length > 34 ? d.reporting_org_name.slice(0, 34) + "…" : d.reporting_org_name)),
              x: top12.map((d) => d.net_disbursement),
              name: "Net Disbursement",
              type: "bar",
              orientation: "h",
              marker: { color: "#2f5e4e" },
            },
          ]}
          layout={{ barmode: "group", margin: { l: 220, r: 20, t: 20, b: 48 }, xaxis: { title: { text: filters.currency } } }}
        />
      </div>

      <div className="space-y-2">
        <h2 className="text-sm font-semibold">Donor Organizations ({data.total} in {filters.currency})</h2>
        <DataTable
          columns={cols}
          rows={data.items}
          rowKey={(r) => `${r.reporting_org_ref}-${r.currency}`}
          page={data.page}
          totalPages={data.total_pages}
          totalItems={data.total}
          onPageChange={setPage}
        />
      </div>
    </div>
  );
};
