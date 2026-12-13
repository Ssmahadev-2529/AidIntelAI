import React, { useState } from "react";
import { Download, FileText, Send } from "lucide-react";
import { api, API_BASE } from "../services/api";
import type { RagAssistantResponse } from "../types/api";
import { ErrorState, LoadingState } from "../components/StateViews";

const SAMPLE_QUESTIONS = [
  "Which countries have the highest development need and what aid does Central African Republic receive?",
  "What are the primary root causes of USD funding gaps in 2015–2026?",
  "How does World Bank WDI poverty and under-5 mortality relate to aid per capita?",
  "Which donors contribute the most USD comparable disbursements and what is their utilization?",
];

export const AiResearchAssistantPage: React.FC = () => {
  const [query, setQuery] = useState(SAMPLE_QUESTIONS[0]);
  const [countryHint, setCountryHint] = useState("");
  const [sectorHint, setSectorHint] = useState("");
  const [result, setResult] = useState<RagAssistantResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const runQuery = async (qText?: string) => {
    const activeQ = (qText ?? query).trim();
    if (activeQ.length < 3) return;
    setLoading(true);
    setError(null);
    try {
      const res = await api.queryAssistant({
        query: activeQ,
        country_code: countryHint.trim() || undefined,
        sector_domain: sectorHint || undefined,
      });
      setResult(res);
    } catch (e: any) {
      setError(e.message || "Research assistant query failed");
    } finally {
      setLoading(false);
    }
  };

  const exportUrl = (fmt: "md" | "pdf") =>
    `${API_BASE}/assistant/export?query=${encodeURIComponent(result?.query || query)}&format=${fmt}` +
    (countryHint ? `&country_code=${encodeURIComponent(countryHint)}` : "") +
    (sectorHint ? `&sector_domain=${encodeURIComponent(sectorHint)}` : "");

  return (
    <div className="space-y-6">
      <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5 space-y-4">
        <div>
          <h2 className="text-[16px] font-medium text-[var(--p-ink)]">
            Grounded AI Research Assistant (TF-IDF + DataStore RAG)
          </h2>
          <p className="text-[13px] text-[var(--p-muted)]">
            Ask analytical questions about countries, donors, sectors, funding gaps, WDI need scores, or methodology.
            Every claim is retrieved strictly from verified Parquet marts and documentation — zero ungrounded hallucination.
          </p>
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            runQuery();
          }}
          className="space-y-3"
        >
          <div className="flex flex-wrap gap-2">
            <input
              type="text"
              aria-label="Research question"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask a research question (e.g., Central African Republic need vs aid, World Bank utilization, WASH gaps)..."
              className="flex-1 min-w-[260px] min-h-[42px] px-3 text-[13px] rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface-2)] text-[var(--p-ink)]"
            />
            <input
              type="text"
              aria-label="Optional country code"
              value={countryHint}
              onChange={(e) => setCountryHint(e.target.value.toUpperCase())}
              placeholder="ISO-2 (opt)"
              className="w-28 min-h-[42px] px-2.5 text-[13px] font-mono rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface-2)] text-[var(--p-ink)]"
            />
            <select
              aria-label="Optional sector domain"
              value={sectorHint}
              onChange={(e) => setSectorHint(e.target.value)}
              className="min-h-[42px] px-2.5 text-[13px] rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface-2)] text-[var(--p-ink)]"
            >
              <option value="">All Sectors (Auto)</option>
              <option value="Health & Reproductive Health">Health &amp; Reproductive Health</option>
              <option value="Education & Skills">Education &amp; Skills</option>
              <option value="Water Supply & Sanitation">Water Supply &amp; Sanitation</option>
              <option value="Energy & Physical Infrastructure">Energy &amp; Physical Infrastructure</option>
              <option value="Poverty, Social & Livelihoods">Poverty, Social &amp; Livelihoods</option>
            </select>
            <button
              type="submit"
              disabled={loading || query.trim().length < 3}
              className="ts-btn inline-flex items-center gap-1.5 min-h-[42px] px-4 rounded-[4px] bg-[var(--p-accent)] text-[var(--p-accent-ink)] text-[13px] font-medium disabled:opacity-50"
            >
              <Send className="w-3.5 h-3.5" /> Query Evidence
            </button>
          </div>
        </form>

        <div className="flex flex-wrap gap-2">
          {SAMPLE_QUESTIONS.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => {
                setQuery(q);
                runQuery(q);
              }}
              className="text-[12px] px-2.5 py-1 rounded-[4px] border border-[var(--p-hairline)] bg-[var(--p-surface-2)] text-[var(--p-muted)] hover:text-[var(--p-ink)]"
            >
              {q.length > 68 ? q.slice(0, 68) + "…" : q}
            </button>
          ))}
        </div>
      </div>

      {loading && <LoadingState label="Retrieving verified dataset records and documentation citations..." />}
      {error && <ErrorState message={error} />}

      {result && !loading && (
        <div className="space-y-5">
          <div className="rounded-[8px] border border-[var(--p-accent)]/40 bg-[var(--p-surface)] p-5 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="text-[12px] font-mono text-[var(--p-accent)]">{result.retrieval_mode}</div>
              <div className="flex gap-2">
                <a
                  href={exportUrl("md")}
                  download
                  className="ts-btn inline-flex items-center gap-1.5 px-3 py-1.5 rounded-[4px] border border-[var(--p-hairline-strong)] text-[12px]"
                >
                  <Download className="w-3.5 h-3.5" /> Export Markdown
                </a>
                <a
                  href={exportUrl("pdf")}
                  download
                  className="ts-btn inline-flex items-center gap-1.5 px-3 py-1.5 rounded-[4px] border border-[var(--p-accent)] text-[var(--p-accent)] text-[12px]"
                >
                  <FileText className="w-3.5 h-3.5" /> Export PDF Brief
                </a>
              </div>
            </div>

            <div className="space-y-2">
              <h3 className="text-[15px] font-medium text-[var(--p-ink)]">Verified Data Findings</h3>
              <ul className="list-disc pl-5 space-y-1.5 text-[13px] text-[var(--p-ink)]">
                {result.verified_facts.map((f, i) => (
                  <li key={i}>{f}</li>
                ))}
              </ul>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2 border-t border-[var(--p-hairline)] text-[12px]">
              <div>
                <div className="font-semibold text-[var(--p-ink)] mb-1">Retrieved Documentation &amp; Marts</div>
                <ul className="space-y-1 text-[var(--p-muted)]">
                  {result.retrieved_documents.map((d, i) => (
                    <li key={i} className="rounded p-2 bg-[var(--p-surface-2)] border border-[var(--p-hairline)]">
                      <div className="font-mono text-[11px] text-[var(--p-accent)]">
                        {d.source} (score {d.relevance_score})
                      </div>
                      <div className="mt-1 line-clamp-3">{d.text}</div>
                    </li>
                  ))}
                </ul>
              </div>
              <div className="space-y-2">
                <div>
                  <div className="font-semibold text-[var(--p-ink)] mb-1">Sources Cited</div>
                  <ul className="list-disc pl-4 text-[var(--p-muted)] font-mono text-[11px] space-y-0.5">
                    {result.sources_cited.map((s) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <div className="font-semibold text-[var(--p-ink)] mb-1">Limitations &amp; Epistemic Guardrails</div>
                  <ul className="list-disc pl-4 text-[var(--p-muted)] space-y-0.5">
                    {result.limitations.map((l, i) => (
                      <li key={i}>{l}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
