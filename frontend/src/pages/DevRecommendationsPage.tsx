import React, { useEffect, useState } from "react";
import { api } from "../services/api";
import type { DevRecommendationsResponse } from "../types/api";
import { ProvenanceBanner } from "../components/ProvenanceBanner";
import { ErrorState, LoadingState } from "../components/StateViews";

export const DevRecommendationsPage: React.FC = () => {
  const [scope, setScope] = useState<"multi_country_co_recipient" | "all_countries">("multi_country_co_recipient");
  const [data, setData] = useState<DevRecommendationsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getDevRecommendations({ scope })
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

  if (loading) return <LoadingState label="Generating evidence-backed allocation recommendations..." />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3">
        <div className="text-[13px] text-[var(--p-ink)]">
          <strong>Decision Intelligence Standard:</strong> Every recommendation distinguishes{" "}
          <em>Verified Observations</em>, <em>Contributing Factors</em>, <em>Hypotheses</em>, and{" "}
          <em>Limitations</em> — never inferring corruption or causation from mismatch alone.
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

      <div className="space-y-4">
        {data.recommendations.map((rec) => (
          <article
            key={rec.id}
            className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5 space-y-3"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="font-mono text-xs font-semibold px-2 py-0.5 rounded bg-[var(--p-surface-2)] border border-[var(--p-hairline)]">
                  {rec.id}
                </span>
                <h2 className="text-[15px] font-medium text-[var(--p-ink)]">{rec.title}</h2>
              </div>
              <div className="flex items-center gap-2 text-xs">
                <span className="px-2 py-0.5 rounded border border-[var(--p-hairline)] text-[var(--p-muted)]">
                  {rec.category}
                </span>
                <span
                  className={`px-2 py-0.5 rounded font-semibold ${
                    rec.priority === "High"
                      ? "bg-rose-500/15 text-rose-700 dark:text-rose-300"
                      : "bg-amber-500/15 text-amber-700 dark:text-amber-300"
                  }`}
                >
                  {rec.priority} Priority
                </span>
              </div>
            </div>

            <p className="text-[13px] text-[var(--p-ink)]">{rec.identified_issue}</p>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 text-[12px]">
              <div className="space-y-1">
                <div className="font-semibold text-[var(--p-ink)]">Potential Contributing Factors</div>
                <ul className="list-disc pl-4 space-y-0.5 text-[var(--p-muted)]">
                  {rec.contributing_factors.map((f, idx) => (
                    <li key={idx}>{f}</li>
                  ))}
                </ul>
              </div>
              <div className="space-y-1">
                <div className="font-semibold text-[var(--p-ink)]">Hypotheses Requiring Further Investigation</div>
                <ul className="list-disc pl-4 space-y-0.5 text-[var(--p-muted)]">
                  {rec.hypotheses_requiring_investigation.map((h, idx) => (
                    <li key={idx}>{h}</li>
                  ))}
                </ul>
              </div>
            </div>

            <div className="rounded-[6px] bg-[var(--p-surface-2)] border border-[var(--p-hairline)] p-3 text-[12px] space-y-1">
              <div>
                <strong className="text-[var(--p-ink)]">Relevant Indicators:</strong>{" "}
                <span className="font-mono">{rec.relevant_indicators.join(", ")}</span>
              </div>
              <div>
                <strong className="text-[var(--p-ink)]">Uncertainty &amp; Limitations:</strong>{" "}
                <span className="text-[var(--p-muted)]">{rec.uncertainty_and_limitations}</span>
              </div>
              <div>
                <strong className="text-[var(--p-accent)]">Suggested Investigation / Action:</strong>{" "}
                <span className="text-[var(--p-ink)]">{rec.suggested_action}</span>
              </div>
            </div>
          </article>
        ))}
      </div>

      <ProvenanceBanner provenance={data.provenance} />
    </div>
  );
};
