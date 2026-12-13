import React, { useEffect, useState } from "react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type { FxConvertedSummaryResponse, OverviewResponse, YearlyTrendItem } from "../types/api";
import { formatCompactMoney, formatMoney, formatPct } from "../utils/format";
import { KpiCard } from "../components/KpiCard";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ErrorState, LoadingState } from "../components/StateViews";

export const ExecutiveOverviewPage: React.FC = () => {
  const { filters } = useFilters();
  const [data, setData] = useState<OverviewResponse | null>(null);
  const [trends, setTrends] = useState<YearlyTrendItem[]>([]);
  const [fxData, setFxData] = useState<FxConvertedSummaryResponse | null>(null);
  const [showFxConverted, setShowFxConverted] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    Promise.all([
      api.getOverview(filters),
      api.getYearlyTrends(filters),
      api.getFxConvertedSummary(filters.year_start, filters.year_end),
    ])
      .then(([ov, tr, fx]) => {
        if (!cancelled) {
          setData(ov);
          setTrends(tr);
          setFxData(fx);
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
  }, [filters]);

  if (loading) return <LoadingState label="Loading Executive Overview from verified Parquet analytics..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const statusCols: ColumnDef<OverviewResponse["status_breakdown"][number]>[] = [
    { key: "status", header: "Activity Status", render: (r) => <span className="font-medium">{r.activity_status_name}</span> },
    { key: "acts", header: "Activities", align: "right", render: (r) => r.activities.toLocaleString() },
    { key: "budget", header: `Budget (${data.currency})`, align: "right", render: (r) => formatMoney(r.budget, data.currency) },
    { key: "disb", header: `Net Disbursement (${data.currency})`, align: "right", render: (r) => formatMoney(r.disbursement, data.currency) },
  ];

  const currCols: ColumnDef<OverviewResponse["all_currency_overview"][number]>[] = [
    { key: "curr", header: "Currency", render: (r) => <span className="font-bold">{r.currency}</span> },
    { key: "cacts", header: "Comparable Acts", align: "right", render: (r) => r.comparable_activities.toLocaleString() },
    { key: "cbud", header: "Comparable Budget (2015–2026)", align: "right", render: (r) => formatCompactMoney(r.comparable_budget_2015_2026, r.currency) },
    { key: "cdisb", header: "Comparable Disb. (2015–2026)", align: "right", render: (r) => formatCompactMoney(r.comparable_disbursement_2015_2026, r.currency) },
    { key: "gap", header: "Funding Gap", align: "right", render: (r) => formatCompactMoney(r.comparable_funding_gap, r.currency) },
    { key: "util", header: "Utilization %", align: "right", render: (r) => formatPct(r.comparable_utilization_pct) },
    { key: "unb", header: "Unbudgeted Disb.", align: "right", render: (r) => formatCompactMoney(r.unbudgeted_disbursement_2015_2026, r.currency) },
  ];

  return (
    <div className="space-y-6">
      {/* Window / currency guardrail banner */}
      <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3 text-[13px] text-[var(--p-ink)]">
        {data.comparable_window_used ? (
          <span>
            Showing native <strong>{data.currency}</strong> figures across{" "}
            <strong>{data.filtered_activities.toLocaleString()}</strong> filtered activities. Comparable Budget vs.
            Disbursement &amp; Utilization enforce the <strong>{data.comparable_window_used}</strong> window where IATI
            transactions and budgets overlap.
          </span>
        ) : (
          <span>
            Note: The selected window ({data.year_start}–{data.year_end}) falls outside the 2015–2026 transaction
            reporting window; comparable gap &amp; utilization KPIs are withheld to prevent period-mismatch distortion.
          </span>
        )}
      </div>

      {/* KPI cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard
          label={`Effective Budget (${data.year_start}–${data.year_end})`}
          value={formatCompactMoney(data.effective_budget_selected, data.currency)}
          subtitle={`${data.filtered_activities.toLocaleString()} activities · Exact: ${formatMoney(data.effective_budget_selected, data.currency)}`}
          accent="blue"
        />
        <KpiCard
          label="Net Disbursement (2015–2026)"
          value={formatCompactMoney(data.total_net_disbursement, data.currency)}
          subtitle={`Gross ${formatCompactMoney(data.total_gross_disbursement, data.currency)} · Reversals ${formatCompactMoney(data.total_reversal_amount, data.currency)}`}
          accent="emerald"
        />
        <KpiCard
          label="Comparable Utilization"
          value={formatPct(data.comparable_utilization_pct)}
          subtitle={`Gap: ${formatCompactMoney(data.comparable_funding_gap, data.currency)} across ${data.comparable_activities.toLocaleString()} activities`}
          accent="amber"
        />
        <KpiCard
          label="Unbudgeted Disbursement"
          value={formatCompactMoney(data.unbudgeted_disbursement, data.currency)}
          subtitle={`${data.unbudgeted_tx_activities.toLocaleString()} activities with disbursements but no budget rows`}
          accent="rose"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium tracking-[-0.01em] mb-1">
            Yearly Effective Budget vs. Net Disbursement ({data.currency})
          </h2>
          <p className="text-[13px] text-[var(--p-muted)] mb-2">
            Filtered by active sidebar selections ({filters.year_start}–{filters.year_end}).
          </p>
          <PlotlyChart
            data={[
              {
                x: trends.map((t) => t.year),
                y: trends.map((t) => t.effective_budget),
                name: "Effective Budget",
                type: "bar",
                marker: { color: "#5a5955" },
              },
              {
                x: trends.map((t) => t.year),
                y: trends.map((t) => t.net_disbursement),
                name: "Net Disbursement",
                type: "scatter",
                mode: "lines+markers",
                line: { color: "#2f5e4e", width: 2.5 },
              },
            ]}
            layout={{ barmode: "group", yaxis: { title: { text: data.currency } } }}
          />
        </div>

        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium tracking-[-0.01em] mb-1">
            Activity Lifecycle Status Breakdown ({data.currency})
          </h2>
          <p className="text-[13px] text-[var(--p-muted)] mb-2">
            Distribution of effective budget and net disbursement by IATI activity status.
          </p>
          <PlotlyChart
            data={[
              {
                x: data.status_breakdown.map((s) => s.activity_status_name),
                y: data.status_breakdown.map((s) => s.budget),
                name: "Budget",
                type: "bar",
                marker: { color: "#5a5955" },
              },
              {
                x: data.status_breakdown.map((s) => s.activity_status_name),
                y: data.status_breakdown.map((s) => s.disbursement),
                name: "Disbursement",
                type: "bar",
                marker: { color: "#2f5e4e" },
              },
            ]}
            layout={{ barmode: "group", yaxis: { title: { text: data.currency } } }}
          />
        </div>
      </div>

      {/* Status breakdown table */}
      <div className="space-y-2">
        <h2 className="text-sm font-semibold">Activity Status Financial Summary ({data.currency})</h2>
        <DataTable columns={statusCols} rows={data.status_breakdown} rowKey={(r) => r.activity_status_name} />
      </div>

      {/* All 16 native currencies matrix & Historical FX View toggle */}
      <div className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-sm font-semibold">
            {showFxConverted
              ? `Historical FX Converted USD Equivalents (${filters.year_start}–${filters.year_end}, WDI PA.NUS.FCRF)`
              : "All 16 Native Currencies (Strictly Separated — No Unconverted Sums)"}
          </h2>
          <div className="flex items-center gap-2 text-[13px]">
            <button
              type="button"
              onClick={() => setShowFxConverted(false)}
              className={`ts-btn min-h-[38px] px-3.5 rounded-[4px] border font-medium ${
                !showFxConverted
                  ? "bg-[var(--p-accent)] text-[var(--p-accent-ink)] border-[var(--p-accent)]"
                  : "bg-[var(--p-surface)] text-[var(--p-ink)] border-[var(--p-hairline-strong)]"
              }`}
            >
              Native Currency View
            </button>
            <button
              type="button"
              onClick={() => setShowFxConverted(true)}
              className={`ts-btn min-h-[38px] px-3.5 rounded-[4px] border font-medium ${
                showFxConverted
                  ? "bg-[var(--p-accent)] text-[var(--p-accent-ink)] border-[var(--p-accent)]"
                  : "bg-[var(--p-surface)] text-[var(--p-ink)] border-[var(--p-hairline-strong)]"
              }`}
            >
              USD Historical FX View
            </button>
          </div>
        </div>

        {!showFxConverted ? (
          <DataTable columns={currCols} rows={data.all_currency_overview} rowKey={(r) => r.currency} />
        ) : fxData ? (
          <div className="space-y-3">
            <div className="rounded-xl border border-emerald-200 dark:border-emerald-900 bg-emerald-50/70 dark:bg-emerald-950/30 p-3 text-xs space-y-1">
              <div>
                <strong>FX Methodology:</strong> {fxData.methodology}
              </div>
              <div>
                <strong>Converted USD Subtotals ({fxData.year_start}–{fxData.year_end}):</strong> Budget{" "}
                <strong>{formatCompactMoney(fxData.converted_usd_budget_subtotal, "USD")}</strong> · Net Disbursement{" "}
                <strong>{formatCompactMoney(fxData.converted_usd_net_disbursement_subtotal, "USD")}</strong>{" "}
                (excludes unconverted currency-year combinations listed separately below).
              </div>
            </div>
            <DataTable
              columns={[
                { key: "c", header: "Native CCY", render: (r) => <span className="font-bold">{r.currency}</span> },
                { key: "nb", header: "Native Budget", align: "right", render: (r) => formatCompactMoney(r.native_budget_total, r.currency) },
                { key: "nd", header: "Native Net Disb.", align: "right", render: (r) => formatCompactMoney(r.native_net_disbursement_total, r.currency) },
                { key: "cb", header: "Converted Budget (USD)", align: "right", render: (r) => formatCompactMoney(r.converted_budget_usd, "USD") },
                { key: "cd", header: "Converted Disb. (USD)", align: "right", render: (r) => formatCompactMoney(r.converted_disbursement_usd, "USD") },
                { key: "cov", header: "Rate Coverage %", align: "right", render: (r) => formatPct(r.coverage_pct) },
              ]}
              rows={fxData.currencies}
              rowKey={(r) => r.currency}
            />
            {fxData.unconverted_remainders.length > 0 && (
              <div className="text-xs text-amber-800 dark:text-amber-300 bg-amber-50/70 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900 rounded-xl p-3">
                <strong>Unconverted Native Remainders ({fxData.unconverted_remainders.length} currency-year pairs):</strong>{" "}
                {fxData.unconverted_remainders
                  .slice(0, 8)
                  .map((u) => `${u.currency} ${u.year} (${formatCompactMoney(u.unconverted_disbursement_native, u.currency)} disb)`)
                  .join(" · ")}
                {fxData.unconverted_remainders.length > 8 ? " …" : ""}
              </div>
            )}
          </div>
        ) : null}
      </div>
    </div>
  );
};
