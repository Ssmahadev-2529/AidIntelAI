import React, { useEffect, useState } from "react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type { CountriesResponse, CountryItem, MultiCountrySplitItem } from "../types/api";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney, formatMoney } from "../utils/format";

export const CountryIntelligencePage: React.FC = () => {
  const { filters, setCountry } = useFilters();
  const [data, setData] = useState<CountriesResponse | null>(null);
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
      .getCountries(filters, page, 25)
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

  if (loading) return <LoadingState label="Loading Country Intelligence..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const top15 = data.items.slice(0, 15);

  const splitCols: ColumnDef<MultiCountrySplitItem>[] = [
    { key: "scope", header: "Activity Scope", render: (r) => <span className="font-semibold">{r.scope}</span> },
    { key: "acts", header: "Activities", align: "right", render: (r) => r.activities.toLocaleString() },
    { key: "gb", header: "Gross Activity Budget", align: "right", render: (r) => formatMoney(r.gross_budget, data.currency) },
    { key: "gd", header: "Gross Net Disb.", align: "right", render: (r) => formatMoney(r.gross_disbursement, data.currency) },
    { key: "ib", header: "India-Weighted Budget", align: "right", render: (r) => formatMoney(r.india_weighted_budget, data.currency) },
    { key: "id", header: "India-Weighted Disb.", align: "right", render: (r) => formatMoney(r.india_weighted_disbursement, data.currency) },
  ];

  const countryCols: ColumnDef<CountryItem>[] = [
    {
      key: "code",
      header: "Country Code",
      render: (r) => (
        <button
          type="button"
          onClick={() => setCountry(r.country_code)}
          className="font-semibold text-blue-600 dark:text-blue-400 hover:underline"
        >
          {r.country_code}
        </button>
      ),
    },
    { key: "acts", header: "Activities", align: "right", render: (r) => r.activity_count.toLocaleString() },
    { key: "wb", header: `Weighted Budget (${data.currency})`, align: "right", render: (r) => formatMoney(r.weighted_budget, data.currency) },
    { key: "wd", header: `Weighted Net Disb. (${data.currency})`, align: "right", render: (r) => formatMoney(r.weighted_net_disbursement, data.currency) },
    { key: "ub", header: "Unweighted Budget Exposure", align: "right", render: (r) => formatCompactMoney(r.unweighted_budget_exposure, data.currency) },
    { key: "ud", header: "Unweighted Disb. Exposure", align: "right", render: (r) => formatCompactMoney(r.unweighted_disbursement_exposure, data.currency) },
  ];

  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm">
        <h2 className="text-sm font-semibold mb-1">Top Recipient Countries by Percentage-Weighted Aid ({data.currency})</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mb-2">
          Showing top {top15.length} countries on current page (percentage-weighted to preserve exact currency totals).
        </p>
        <PlotlyChart
          height={400}
          data={[
            {
              x: top15.map((c) => c.country_code),
              y: top15.map((c) => c.weighted_budget),
              name: "Weighted Budget",
              type: "bar",
              marker: { color: "#5a5955" },
            },
            {
              x: top15.map((c) => c.country_code),
              y: top15.map((c) => c.weighted_net_disbursement),
              name: "Weighted Net Disb.",
              type: "bar",
              marker: { color: "#2f5e4e" },
            },
          ]}
          layout={{ barmode: "group", yaxis: { type: "log", title: { text: `${data.currency} (log scale)` } } }}
        />
      </div>

      {data.multi_country_split.length > 0 && (
        <div className="space-y-2">
          <h2 className="text-sm font-semibold">Single-Country vs. Multi-Country Allocation Impact ({data.currency})</h2>
          <DataTable columns={splitCols} rows={data.multi_country_split} rowKey={(r) => r.scope} />
        </div>
      )}

      <div className="space-y-2">
        <h2 className="text-sm font-semibold">All Recipient Countries ({data.total} in {data.currency})</h2>
        <DataTable
          columns={countryCols}
          rows={data.items}
          rowKey={(r) => r.country_code}
          page={data.page}
          totalPages={data.total_pages}
          totalItems={data.total}
          onPageChange={setPage}
        />
      </div>
    </div>
  );
};
