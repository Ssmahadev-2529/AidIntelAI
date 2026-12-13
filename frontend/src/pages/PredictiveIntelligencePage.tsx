import React, { useEffect, useState } from "react";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type { MlAnomaliesResponse, MlForecastResponse } from "../types/api";
import { KpiCard } from "../components/KpiCard";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ErrorState, LoadingState } from "../components/StateViews";
import { formatCompactMoney, formatMoney, formatPct } from "../utils/format";

export const PredictiveIntelligencePage: React.FC = () => {
  const { filters } = useFilters();
  const [anom, setAnom] = useState<MlAnomaliesResponse | null>(null);
  const [fc, setFc] = useState<MlForecastResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    Promise.all([api.getMlAnomalies(filters.currency, 25), api.getMlForecast(filters.currency, 3)])
      .then(([a, f]) => {
        if (!cancelled) {
          setAnom(a);
          setFc(f);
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
  }, [filters.currency]);

  if (loading) return <LoadingState label="Running IsolationForest & chronological forecasting models..." />;
  if (error) return <ErrorState message={error} />;
  if (!anom || !fc) return null;

  const evalCols: ColumnDef<MlForecastResponse["evaluation"][number]>[] = [
    { key: "model", header: "Model (Chronological Holdout 2023–2025)", render: (r) => <span className="font-semibold">{r.model}</span> },
    { key: "mae", header: `MAE (${fc.currency})`, align: "right", render: (r) => formatCompactMoney(r.mae, fc.currency) },
    { key: "rmse", header: `RMSE (${fc.currency})`, align: "right", render: (r) => formatCompactMoney(r.rmse, fc.currency) },
    { key: "r2", header: "Out-of-Sample R²", align: "right", render: (r) => r.r2.toFixed(4) },
    { key: "n", header: "Test Pairs", align: "right", render: (r) => r.n.toLocaleString() },
  ];

  const anomCols: ColumnDef<MlAnomaliesResponse["anomalies"][number]>[] = [
    { key: "id", header: "IATI Identifier", render: (r) => <span className="font-mono text-xs">{r.iati_identifier}</span> },
    { key: "donor", header: "Reporting Org", render: (r) => r.reporting_org_name || "—" },
    { key: "score", header: "Anomaly Score", align: "right", render: (r) => <span className="font-bold text-rose-600 dark:text-rose-400">{r.anomaly_score.toFixed(3)}</span> },
    { key: "bud", header: `Budget (${anom.currency})`, align: "right", render: (r) => formatCompactMoney(r.aligned_budget_2015_2026, anom.currency) },
    { key: "disb", header: `Net Disb. (${anom.currency})`, align: "right", render: (r) => formatCompactMoney(r.net_disbursement_2015_2026, anom.currency) },
    { key: "reasons", header: "Detected Drivers & Robust Z", render: (r) => (
      <div className="space-y-1 text-xs">
        <div>{r.reasons.join(" · ")}</div>
        {r.top_feature_drivers && (
          <div className="font-mono text-[11px] text-[var(--p-muted)]">
            {r.top_feature_drivers.map((d) => `${d.feature}: z=${d.robust_abs_z}`).join(" | ")}
          </div>
        )}
      </div>
    ) },
  ];

  const donorCols: ColumnDef<MlAnomaliesResponse["unusual_donors"][number]>[] = [
    { key: "name", header: "Donor", render: (r) => <span className="font-medium">{r.reporting_org_name}</span> },
    { key: "tot", header: "Total Acts", align: "right", render: (r) => r.total_activities.toLocaleString() },
    { key: "flg", header: "Flagged", align: "right", render: (r) => r.flagged_activities.toLocaleString() },
    { key: "rate", header: "Flagged Rate %", align: "right", render: (r) => formatPct(r.flagged_rate_pct) },
    { key: "exp", header: `Flagged Net Disb. (${anom.currency})`, align: "right", render: (r) => formatCompactMoney(r.flagged_disbursement, anom.currency) },
  ];

  const nextYear = fc.forecasts[0];

  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-amber-200 dark:border-amber-900 bg-amber-50/70 dark:bg-amber-950/30 px-4 py-3 text-xs text-amber-950 dark:text-amber-200">
        <strong>{fc.label}:</strong> {fc.methodology_note} <br />
        <strong>Anomaly Notice:</strong> {anom.disclaimer}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard label="Winning Chronological Model" value={fc.selected_model} subtitle={`Train: ${fc.train_window} · Test: ${fc.test_window}`} accent="blue" />
        <KpiCard
          label={nextYear ? `${nextYear.year} Est. Disbursement (ESTIMATE)` : "Forecast"}
          value={nextYear ? formatCompactMoney(nextYear.predicted_disbursement, fc.currency) : "N/A"}
          subtitle={nextYear ? `90% CI: ${formatCompactMoney(nextYear.ci_90_lower, fc.currency)} – ${formatCompactMoney(nextYear.ci_90_upper, fc.currency)}` : undefined}
          accent="emerald"
        />
        <KpiCard
          label="Flagged Financial Anomalies"
          value={`${anom.flagged_count} / ${anom.total_evaluated}`}
          subtitle={`${anom.flagged_share_pct}% flagged via ${anom.method}`}
          accent="rose"
        />
        <KpiCard
          label={nextYear ? `${nextYear.year} Est. Gap vs Scheduled` : "Estimated Gap"}
          value={nextYear ? formatCompactMoney(nextYear.estimated_funding_gap, fc.currency) : "N/A"}
          subtitle={nextYear ? `Scheduled budget: ${formatMoney(nextYear.scheduled_budget, fc.currency)}` : undefined}
          accent="amber"
        />
      </div>

      {/* Forecast Chart */}
      <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm">
        <h2 className="text-sm font-semibold mb-1">
          Historical Actuals vs. Out-of-Sample Forecast (ESTIMATE, 90% CI) — {fc.currency}
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mb-2">
          Historical full years 2015–2025 shown solid; dashed forecast line + shaded 90% interval represent estimates only.
        </p>
        <PlotlyChart
          data={[
            {
              x: fc.historical.filter((h) => h.year <= 2025).map((h) => h.year),
              y: fc.historical.filter((h) => h.year <= 2025).map((h) => h.actual_net_disbursement),
              name: "Historical Actual Net Disb.",
              type: "scatter",
              mode: "lines+markers",
              line: { color: "#1c1c1c", width: 2.5 },
            },
            {
              x: fc.forecasts.map((f) => f.year),
              y: fc.forecasts.map((f) => f.predicted_disbursement),
              name: "Forecast Estimate (Point)",
              type: "scatter",
              mode: "lines+markers",
              line: { color: "#2f5e4e", width: 2.5, dash: "dash" },
            },
            {
              x: fc.forecasts.map((f) => f.year),
              y: fc.forecasts.map((f) => f.ci_90_upper),
              name: "90% CI Upper",
              type: "scatter",
              mode: "lines",
              line: { color: "#8fa68e", width: 1, dash: "dot" },
            },
            {
              x: fc.forecasts.map((f) => f.year),
              y: fc.forecasts.map((f) => f.ci_90_lower),
              name: "90% CI Lower",
              type: "scatter",
              mode: "lines",
              fill: "tonexty",
              fillcolor: "rgba(143,166,142,0.18)",
              line: { color: "#8fa68e", width: 1, dash: "dot" },
            },
          ]}
          layout={{ yaxis: { title: { text: fc.currency } } }}
        />
      </div>

      {fc.feature_importance && fc.feature_importance.length > 0 && (
        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium mb-1">
            Explainable ML: Permutation Feature Importance ({fc.selected_model})
          </h2>
          <p className="text-[12px] text-[var(--p-muted)] mb-2">
            Measured on held-out 2023–2025 transitions (`n_repeats = 5`): quantifies which historical covariates drive forecast accuracy.
          </p>
          <PlotlyChart
            height={260}
            data={[
              {
                type: "bar",
                orientation: "h",
                y: [...fc.feature_importance].reverse().map((f) => f.feature),
                x: [...fc.feature_importance].reverse().map((f) => f.relative_share_pct),
                marker: { color: "#2f5e4e" },
              },
            ]}
            layout={{
              margin: { l: 120, r: 20, t: 10, b: 36 },
              xaxis: { title: { text: "Relative Permutation Share (%)" } },
            }}
          />
        </div>
      )}

      {fc.evaluation.length > 0 && (
        <div className="space-y-2">
          <h2 className="text-sm font-semibold">Chronological Test Set Benchmark (2023–2025 Holdout)</h2>
          <DataTable columns={evalCols} rows={fc.evaluation} rowKey={(r) => r.model} />
        </div>
      )}

      <div className="space-y-2">
        <h2 className="text-sm font-semibold">Top Flagged Activity Financial Outliers ({anom.currency})</h2>
        <DataTable columns={anomCols} rows={anom.anomalies} rowKey={(r) => r.iati_identifier} />
      </div>

      <div className="space-y-2">
        <h2 className="text-sm font-semibold">Donors with Highest Outlier Concentration ({anom.currency})</h2>
        <DataTable columns={donorCols} rows={anom.unusual_donors} rowKey={(r) => r.reporting_org_ref} />
      </div>
    </div>
  );
};
