import React, { useEffect, useState } from "react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type { PaginatedResponse, SectorItem } from "../types/api";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatMoney, formatPct } from "../utils/format";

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
  const topGapSectors = [...data.items]
    .filter((s) => s.comparable_budget > 0)
    .sort((a, b) => Math.abs(b.comparable_funding_gap) - Math.abs(a.comparable_funding_gap))
    .slice(0, 10)
    .reverse();

  const cols: ColumnDef<SectorItem>[] = [
    { key: "code", header: "DAC Code", render: (r) => <span className="font-mono text-xs">{r.sector_code}</span> },
    {
      key: "name",
      header: "Sector Name",
      render: (r) => (
        <button
          type="button"
          onClick={() => setSector(r.sector_name === filters.sector ? "" : r.sector_name)}
          className="font-medium text-[var(--p-accent)] hover:underline text-left"
        >
          {r.sector_name}
        </button>
      ),
    },
    { key: "acts", header: "Acts", align: "right", render: (r) => r.activity_count.toLocaleString() },
    { key: "wb", header: `Weighted Budget (${filters.currency})`, align: "right", render: (r) => formatMoney(r.weighted_budget, filters.currency) },
    { key: "wd", header: `Weighted Disb. (${filters.currency})`, align: "right", render: (r) => formatMoney(r.weighted_net_disbursement, filters.currency) },
    {
      key: "gap",
      header: "Comp. Gap (2015–2026)",
      align: "right",
      render: (r) => (
        <span className={r.comparable_funding_gap > 0 ? "text-[#b7791f] dark:text-[#d69e2e] font-medium" : "text-[#9b2c2c] dark:text-[#e57373] font-medium"}>
          {formatMoney(r.comparable_funding_gap, filters.currency)}
        </span>
      ),
    },
    { key: "util", header: "Comp. Util %", align: "right", render: (r) => formatPct(r.utilization_pct) },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium mb-1">
            Top DAC Sectors: Budget vs. Net Disbursement ({filters.currency})
          </h2>
          <p className="text-[13px] text-[var(--p-muted)] mb-2">
            Allocations split by explicit IATI sector percentages so multi-sector activities never double-count funds.
          </p>
          <PlotlyChart
            height={420}
            data={[
              {
                y: top12.map((s) => (s.sector_name.length > 34 ? s.sector_name.slice(0, 34) + "…" : s.sector_name)),
                x: top12.map((s) => s.weighted_budget),
                name: "Weighted Budget",
                type: "bar",
                orientation: "h",
                marker: { color: "#5a5955" },
              },
              {
                y: top12.map((s) => (s.sector_name.length > 34 ? s.sector_name.slice(0, 34) + "…" : s.sector_name)),
                x: top12.map((s) => s.weighted_net_disbursement),
                name: "Weighted Net Disb.",
                type: "bar",
                orientation: "h",
                marker: { color: "#2f5e4e" },
              },
            ]}
            layout={{ barmode: "group", margin: { l: 215, r: 20, t: 20, b: 48 }, xaxis: { title: { text: filters.currency } } }}
          />
        </div>

        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium mb-1">
            Comparable Sector Funding Gaps (2015–2026, {filters.currency})
          </h2>
          <p className="text-[13px] text-[var(--p-muted)] mb-2">
            Computed strictly on ALIGNED_COMPARABLE budgeted activities (Budget − Disbursement; positive = under-disbursed).
          </p>
          <PlotlyChart
            height={420}
            data={[
              {
                y: topGapSectors.map((s) => (s.sector_name.length > 34 ? s.sector_name.slice(0, 34) + "…" : s.sector_name)),
                x: topGapSectors.map((s) => s.comparable_funding_gap),
                name: "Comparable Funding Gap",
                type: "bar",
                orientation: "h",
                marker: {
                  color: topGapSectors.map((s) => (s.comparable_funding_gap >= 0 ? "#b7791f" : "#9b2c2c")),
                },
              },
            ]}
            layout={{ margin: { l: 215, r: 20, t: 20, b: 48 }, xaxis: { title: { text: filters.currency } } }}
          />
        </div>
      </div>

      <div className="space-y-2">
        <h2 className="text-[15px] font-medium">Sector Breakdown ({data.total} sectors matching filters)</h2>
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
