import React, { useEffect, useState } from "react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type { PaginatedResponse, SectorItem } from "../types/api";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatMoney } from "../utils/format";

export const SectorIntelligencePage: React.FC = () => {
  const { filters, setSector } = useFilters();
  const [data, setData] = useState<PaginatedResponse<SectorItem> | null>(null);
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
      .getSectors(filters, page, 25)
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

  if (loading) return <LoadingState label="Loading Sector Intelligence..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const top12 = [...data.items].slice(0, 12).reverse();

  const cols: ColumnDef<SectorItem>[] = [
    { key: "code", header: "DAC Code", render: (r) => <span className="font-mono text-xs">{r.sector_code}</span> },
    {
      key: "name",
      header: "Sector Name",
      render: (r) => (
        <button
          type="button"
          onClick={() => setSector(r.sector_name)}
          className="font-medium text-blue-600 dark:text-blue-400 hover:underline text-left"
        >
          {r.sector_name}
        </button>
      ),
    },
    { key: "acts", header: "Activities", align: "right", render: (r) => r.activity_count.toLocaleString() },
    { key: "wb", header: `Weighted Budget (${filters.currency})`, align: "right", render: (r) => formatMoney(r.weighted_budget, filters.currency) },
    { key: "wd", header: `Weighted Disb. (${filters.currency})`, align: "right", render: (r) => formatMoney(r.weighted_net_disbursement, filters.currency) },
    { key: "winb", header: "India-Weighted Budget", align: "right", render: (r) => formatMoney(r.weighted_in_budget, filters.currency) },
    { key: "wind", header: "India-Weighted Disb.", align: "right", render: (r) => formatMoney(r.weighted_in_disbursement, filters.currency) },
  ];

  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm">
        <h2 className="text-sm font-semibold mb-1">Top DAC Sectors by Weighted Budget &amp; Disbursement ({filters.currency})</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mb-2">
          Allocations split by explicit IATI sector percentages so multi-sector activities never double-count funds.
        </p>
        <PlotlyChart
          height={440}
          data={[
            {
              y: top12.map((s) => (s.sector_name.length > 36 ? s.sector_name.slice(0, 36) + "…" : s.sector_name)),
              x: top12.map((s) => s.weighted_budget),
              name: "Weighted Budget",
              type: "bar",
              orientation: "h",
              marker: { color: "#5a5955" },
            },
            {
              y: top12.map((s) => (s.sector_name.length > 36 ? s.sector_name.slice(0, 36) + "…" : s.sector_name)),
              x: top12.map((s) => s.weighted_net_disbursement),
              name: "Weighted Net Disb.",
              type: "bar",
              orientation: "h",
              marker: { color: "#2f5e4e" },
            },
          ]}
          layout={{ barmode: "group", margin: { l: 230, r: 20, t: 20, b: 48 }, xaxis: { title: { text: filters.currency } } }}
        />
      </div>

      <div className="space-y-2">
        <h2 className="text-sm font-semibold">Sector Breakdown ({data.total} sectors matching filters)</h2>
        <DataTable
          columns={cols}
          rows={data.items}
          rowKey={(r) => `${r.sector_code}-${r.sector_vocabulary}`}
          page={data.page}
          totalPages={data.total_pages}
          totalItems={data.total}
          onPageChange={setPage}
        />
      </div>
    </div>
  );
};
