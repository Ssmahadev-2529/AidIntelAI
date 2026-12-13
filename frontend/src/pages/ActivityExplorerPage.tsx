import React, { useEffect, useState } from "react";
import { X } from "lucide-react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type { ActivityDetailResponse, ActivityListItem, PaginatedResponse } from "../types/api";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatMoney, formatPct } from "../utils/format";

export const ActivityExplorerPage: React.FC = () => {
  const { filters } = useFilters();
  const [compStatus, setCompStatus] = useState("");
  const [data, setData] = useState<PaginatedResponse<ActivityListItem> | null>(null);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [detail, setDetail] = useState<ActivityDetailResponse | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState<string | null>(null);

  useEffect(() => {
    setPage(1);
  }, [filters, compStatus]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getActivities({ ...filters, comparability_status: compStatus || undefined }, page, 25)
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
  }, [filters, compStatus, page]);

  const openDetail = (id: string) => {
    setSelectedId(id);
    setDetail(null);
    setDetailError(null);
    setDetailLoading(true);
    api
      .getActivityDetail(id)
      .then(setDetail)
      .catch((e: Error) => setDetailError(e.message))
      .finally(() => setDetailLoading(false));
  };

  if (loading) return <LoadingState label="Searching IATI Activity Registry..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const cols: ColumnDef<ActivityListItem>[] = [
    {
      key: "id",
      header: "IATI Identifier",
      render: (r) => <span className="font-mono text-xs text-blue-600 dark:text-blue-400 font-semibold">{r.iati_identifier}</span>,
    },
    { key: "title", header: "Activity Title", render: (r) => <span className="line-clamp-1 max-w-sm">{r.title_narrative || "—"}</span> },
    { key: "donor", header: "Donor", render: (r) => r.reporting_org_name || "—" },
    { key: "status", header: "Comparability", render: (r) => <span className="text-xs px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800">{r.comparability_status}</span> },
    { key: "bud", header: `Budget 2015–2026 (${filters.currency})`, align: "right", render: (r) => formatMoney(r.aligned_budget_2015_2026, r.currency) },
    { key: "disb", header: `Net Disb. (${filters.currency})`, align: "right", render: (r) => formatMoney(r.net_disbursement_2015_2026, r.currency) },
    { key: "util", header: "Util. %", align: "right", render: (r) => formatPct(r.aligned_utilization_pct) },
  ];

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2 text-xs">
          <span className="font-semibold text-slate-600 dark:text-slate-300">Comparability Cohort:</span>
          <select
            aria-label="Comparability status filter"
            value={compStatus}
            onChange={(e) => setCompStatus(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900"
          >
            <option value="">All Cohorts</option>
            <option value="ALIGNED_COMPARABLE">ALIGNED_COMPARABLE</option>
            <option value="UNBUDGETED_TRANSACTION_ACTIVITY">UNBUDGETED_TRANSACTION_ACTIVITY</option>
            <option value="BUDGETED_NO_DISBURSEMENT">BUDGETED_NO_DISBURSEMENT</option>
            <option value="OUT_OF_WINDOW_BUDGET_ONLY">OUT_OF_WINDOW_BUDGET_ONLY</option>
          </select>
        </div>
        <div className="text-xs text-slate-500">Click any activity row to inspect budgets &amp; transactions.</div>
      </div>

      <DataTable
        columns={cols}
        rows={data.items}
        rowKey={(r) => `${r.iati_identifier}-${r.currency}`}
        onRowClick={(r) => openDetail(r.iati_identifier)}
        page={data.page}
        totalPages={data.total_pages}
        totalItems={data.total}
        onPageChange={setPage}
      />

      {selectedId && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl max-w-4xl w-full max-h-[88vh] flex flex-col shadow-2xl">
            <div className="px-5 py-3.5 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
              <div>
                <div className="text-xs text-slate-500 font-mono">{selectedId}</div>
                <div className="text-sm font-bold">{detail?.activity?.title_narrative || "Activity Inspection"}</div>
              </div>
              <button
                type="button"
                onClick={() => setSelectedId(null)}
                className="p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800"
                aria-label="Close activity detail"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="p-5 overflow-y-auto space-y-4 text-xs">
              {detailLoading && <LoadingState label="Loading raw budget & transaction sample..." />}
              {detailError && <ErrorState message={detailError} />}
              {detail && (
                <>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 bg-slate-50 dark:bg-slate-950 p-3 rounded-xl">
                    <div>
                      <div className="text-slate-500">Donor</div>
                      <div className="font-semibold">{detail.activity.reporting_org_name || "—"}</div>
                    </div>
                    <div>
                      <div className="text-slate-500">Status</div>
                      <div className="font-semibold">{detail.activity.activity_status_name || "—"}</div>
                    </div>
                    <div>
                      <div className="text-slate-500">Budget Lines</div>
                      <div className="font-semibold">{detail.budget_lines_total.toLocaleString()}</div>
                    </div>
                    <div>
                      <div className="text-slate-500">Transaction Lines</div>
                      <div className="font-semibold">{detail.transaction_lines_total.toLocaleString()}</div>
                    </div>
                  </div>

                  <div>
                    <h3 className="font-semibold mb-1.5">Currency Financial Summary</h3>
                    <div className="overflow-x-auto border border-slate-200 dark:border-slate-800 rounded-lg">
                      <table className="w-full text-left">
                        <thead className="bg-slate-50 dark:bg-slate-950 text-slate-500">
                          <tr>
                            <th className="p-2">Currency</th>
                            <th className="p-2">Comparability</th>
                            <th className="p-2 text-right">Aligned Budget</th>
                            <th className="p-2 text-right">Net Disb.</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                          {detail.currencies.map((c, idx) => (
                            <tr key={idx}>
                              <td className="p-2 font-bold">{String(c.currency)}</td>
                              <td className="p-2">{String(c.comparability_status)}</td>
                              <td className="p-2 text-right">{formatMoney(Number(c.aligned_budget_2015_2026 || 0), String(c.currency))}</td>
                              <td className="p-2 text-right">{formatMoney(Number(c.net_disbursement_2015_2026 || 0), String(c.currency))}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
