import React, { useEffect, useState } from "react";
import { api } from "../services/api";
import type { DevStatisticalAnalysisResponse } from "../types/api";
import { KpiCard } from "../components/KpiCard";
import { PlotlyChart } from "../components/PlotlyChart";
import { ProvenanceBanner } from "../components/ProvenanceBanner";
import { ErrorState, LoadingState } from "../components/StateViews";

export const DevStatisticalAnalysisPage: React.FC = () => {
  const [scope, setScope] = useState<"multi_country_co_recipient" | "all_countries">("multi_country_co_recipient");
  const [data, setData] = useState<DevStatisticalAnalysisResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getDevStatisticalAnalysis({ scope })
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
  }, [scope]);

  if (loading) return <LoadingState label="Running Pearson, Spearman, OLS, and ANOVA hypothesis tests..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  const pearsonLog = data.correlation_tests[0];
  const spearman = data.correlation_tests[1];
  const ols = data.ols_regression;
  const anovaQ = data.anova_tests[0];

  const xs = data.scatter_points.map((p) => p.need_index || 0);
  const ys = data.scatter_points.map((p) => p.log1p_aid_pc);
  const olsLineY =
    ols.slope !== undefined && ols.intercept !== undefined ? xs.map((x) => ols.intercept! + ols.slope! * x) : [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3">
        <div className="text-[13px] text-[var(--p-ink)]">
          <strong>Statistical Scope Guardrail:</strong> Statistical correlation and ANOVA never imply causation.
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setScope("multi_country_co_recipient")}
            className={`ts-btn min-h-[36px] px-3 rounded-[4px] text-[13px] font-medium border ${
              scope === "multi_country_co_recipient"
                ? "bg-[var(--p-accent)] text-[var(--p-accent-ink)] border-[var(--p-accent)]"
                : "border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
            }`}
          >
            Co-Recipients (Excl. IN)
          </button>
          <button
            type="button"
            onClick={() => setScope("all_countries")}
            className={`ts-btn min-h-[36px] px-3 rounded-[4px] text-[13px] font-medium border ${
              scope === "all_countries"
                ? "bg-[var(--p-accent)] text-[var(--p-accent-ink)] border-[var(--p-accent)]"
                : "border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
            }`}
          >
            All Countries (Incl. IN)
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
        <KpiCard
          label="Spearman rho (Need vs Aid/Cap)"
          value={spearman?.statistic !== null ? `${spearman.statistic.toFixed(4)}` : "N/A"}
          subtitle={`p=${spearman?.p_value} · CI ${spearman?.confidence_interval_95?.join(" to ") ?? "N/A"}`}
          accent="emerald"
        />
        <KpiCard
          label="Pearson r (Need vs log Aid/Cap)"
          value={pearsonLog?.statistic !== null ? `${pearsonLog.statistic.toFixed(4)}` : "N/A"}
          subtitle={`p=${pearsonLog?.p_value} · n=${pearsonLog?.sample_n}`}
          accent="amber"
        />
        <KpiCard
          label="OLS Variance Explained (R²)"
          value={ols.r_squared !== undefined ? `${(ols.r_squared * 100).toFixed(2)}%` : "N/A"}
          subtitle={`Slope: ${ols.slope ?? "N/A"} (CI ${ols.slope_ci_95?.join(" to ") ?? "N/A"})`}
          accent="slate"
        />
        <KpiCard
          label="ANOVA Need Quartiles (F)"
          value={anovaQ ? `F = ${anovaQ.f_statistic.toFixed(2)}` : "N/A"}
          subtitle={anovaQ ? `p = ${anovaQ.p_value} (${anovaQ.significant_at_0_05 ? "Significant" : "NS"})` : "N/A"}
          accent="blue"
        />
      </div>

      <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
        <h2 className="text-[15px] font-medium text-[var(--p-ink)]">
          Development Need Index vs. log1p(Aid Per Capita USD) with OLS Fit
        </h2>
        <p className="text-[12px] text-[var(--p-muted)] mb-2">
          Each point represents one WDI-scored recipient country (hover for country code, Aid/Capita USD, and Mismatch category)
        </p>
        <PlotlyChart
          height={360}
          data={[
            {
              type: "scatter",
              mode: "markers",
              name: "Recipient Countries",
              x: xs,
              y: ys,
              text: data.scatter_points.map(
                (p) => `${p.country_code} · ${p.country_name} ($${p.aid_per_capita_usd?.toFixed(4)}/cap, ${p.mismatch_category})`
              ),
              marker: { color: "#2f5e4e", size: 8, opacity: 0.75 },
            },
            ...(olsLineY.length > 0
              ? [
                  {
                    type: "scatter" as const,
                    mode: "lines" as const,
                    name: `OLS Fit (R²=${ols.r_squared})`,
                    x: xs,
                    y: olsLineY,
                    line: { color: "#9b2c2c", width: 2, dash: "dash" as const },
                  },
                ]
              : []),
          ]}
          layout={{
            margin: { l: 64, r: 20, t: 12, b: 48 },
            xaxis: { title: { text: "Development Need Index (0–100)" } },
            yaxis: { title: { text: "log1p(Aid per Capita USD)" } },
            legend: { orientation: "h", y: -0.18 },
          }}
        />
      </div>

      {/* Hypothesis Testing Ledger */}
      <section className="space-y-3">
        <h2 className="text-[15px] font-medium text-[var(--p-ink)]">Formal Hypothesis Tests (H0 / H1, Statistics, P-values &amp; 95% CIs)</h2>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {data.correlation_tests.map((t) => (
            <div key={t.test_name} className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-4 text-[12px] space-y-1.5">
              <div className="flex items-center justify-between gap-2">
                <h3 className="text-[14px] font-medium text-[var(--p-ink)]">{t.test_name}</h3>
                <span className={`font-mono px-2 py-0.5 rounded text-[11px] ${t.significant_at_0_05 ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300" : "bg-slate-500/15 text-[var(--p-muted)]"}`}>
                  p = {t.p_value}
                </span>
              </div>
              <p><strong>H0:</strong> {t.null_hypothesis}</p>
              <p><strong>H1:</strong> {t.alternative_hypothesis}</p>
              <p className="font-mono text-[var(--p-ink)]">
                Stat = {t.statistic} · 95% CI: {t.confidence_interval_95 ? `[${t.confidence_interval_95.join(", ")}]` : "N/A"} · n = {t.sample_n}
              </p>
              <p className="text-[var(--p-ink)]"><strong>Interpretation:</strong> {t.interpretation}</p>
              <p className="text-[var(--p-muted)]"><strong>Limitations:</strong> {t.limitations}</p>
            </div>
          ))}
        </div>

        {data.hypothesis_tests && data.hypothesis_tests.length > 0 && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 pt-2">
            {data.hypothesis_tests.map((ht, idx) => (
              <div key={`${ht.test_name}-${idx}`} className="rounded-[8px] border border-[var(--p-accent)]/40 bg-[var(--p-surface)] p-4 text-[12px] space-y-1.5">
                <div className="flex items-center justify-between gap-2">
                  <div>
                    <span className="text-[11px] font-mono uppercase text-[var(--p-accent)]">{ht.test_type}</span>
                    <h3 className="text-[14px] font-medium text-[var(--p-ink)]">{ht.test_name}</h3>
                  </div>
                  <span className={`font-mono px-2 py-0.5 rounded text-[11px] ${ht.significant_at_0_05 ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300" : "bg-slate-500/15 text-[var(--p-muted)]"}`}>
                    p = {ht.p_value} (alpha={ht.significance_level})
                  </span>
                </div>
                <p><strong>H0:</strong> {ht.null_hypothesis}</p>
                <p><strong>H1:</strong> {ht.alternative_hypothesis}</p>
                <p className="font-mono text-[var(--p-ink)]">
                  Stat = {ht.test_statistic} · n = {ht.sample_n}
                  {ht.confidence_interval_95 ? ` · 95% CI [${ht.confidence_interval_95.join(", ")}]` : ""}
                </p>
                {ht.assumption_diagnostics && (
                  <p className="text-[var(--p-muted)]"><strong>Diagnostics:</strong> {ht.assumption_diagnostics}</p>
                )}
                <p className="text-[var(--p-ink)]"><strong>Interpretation:</strong> {ht.interpretation}</p>
                <p className="text-[var(--p-muted)]"><strong>Limitations:</strong> {ht.limitations}</p>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* ANOVA Group Breakdown */}
      {data.anova_tests.length > 0 && (
        <section className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          {data.anova_tests.map((a) => (
            <div key={a.test_name} className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-4 text-[12px] space-y-2">
              <div className="flex items-center justify-between gap-2">
                <h3 className="text-[14px] font-medium text-[var(--p-ink)]">{a.test_name}</h3>
                <span className="font-mono font-semibold text-[var(--p-accent)]">F={a.f_statistic} (p={a.p_value})</span>
              </div>
              <p className="text-[var(--p-muted)]"><strong>H0:</strong> {a.null_hypothesis}</p>
              <table className="w-full text-[12px] border-collapse">
                <thead className="bg-[var(--p-surface-2)] border-b border-[var(--p-hairline)] text-left">
                  <tr>
                    <th className="py-1.5 px-2">Group</th>
                    <th className="py-1.5 px-2 text-right">n</th>
                    <th className="py-1.5 px-2 text-right">Mean Need</th>
                    <th className="py-1.5 px-2 text-right">Mean Aid/Cap</th>
                    <th className="py-1.5 px-2 text-right">Median Aid/Cap</th>
                  </tr>
                </thead>
                <tbody>
                  {a.groups.map((g) => (
                    <tr key={g.group} className="border-b border-[var(--p-hairline)]">
                      <td className="py-1.5 px-2 font-medium">{g.group}</td>
                      <td className="py-1.5 px-2 text-right font-mono">{g.n}</td>
                      <td className="py-1.5 px-2 text-right font-mono">{g.mean_need_index.toFixed(1)}</td>
                      <td className="py-1.5 px-2 text-right font-mono">${g.mean_aid_pc_usd.toFixed(4)}</td>
                      <td className="py-1.5 px-2 text-right font-mono">${g.median_aid_pc_usd.toFixed(4)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="text-[var(--p-muted)]">{a.limitations}</p>
            </div>
          ))}
        </section>
      )}

      <ProvenanceBanner provenance={data.provenance} />
    </div>
  );
};
