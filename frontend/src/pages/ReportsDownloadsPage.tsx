import React, { useEffect, useState } from "react";
import { Download, FileSpreadsheet, FileText, Upload } from "lucide-react";
import { useFilters } from "../hooks/useFilters";
import { API_BASE } from "../services/api";

interface ReportCatalogItem {
  id: string;
  title: string;
  description: string;
  formats: string[];
}

export const ReportsDownloadsPage: React.FC = () => {
  const { filters } = useFilters();
  const [catalog, setCatalog] = useState<ReportCatalogItem[]>([]);
  const [history, setHistory] = useState<Record<string, any>[]>([]);
  const [datasetType, setDatasetType] = useState("activity");
  const [file, setFile] = useState<File | null>(null);
  const [stageResult, setStageResult] = useState<Record<string, any> | null>(null);
  const [stageError, setStageError] = useState<string | null>(null);

  useEffect(() => {
    fetch(`${API_BASE}/reports/catalog`)
      .then((r) => r.json())
      .then((d) => setCatalog(d.reports || []))
      .catch(() => {});
    fetch(`${API_BASE}/ingestion/history`)
      .then((r) => r.json())
      .then((d) => setHistory(d.runs || []))
      .catch(() => {});
  }, []);

  const handleStageUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setStageError(null);
    setStageResult(null);
    const form = new FormData();
    form.append("dataset_type", datasetType);
    form.append("file", file);
    const token = localStorage.getItem("aidintel_token");
    const headers: Record<string, string> = {};
    if (token) headers["Authorization"] = `Bearer ${token}`;

    try {
      const res = await fetch(`${API_BASE}/ingestion/stage-csv`, { method: "POST", body: form, headers });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
      setStageResult(data);
      const h = await fetch(`${API_BASE}/ingestion/history`).then((r) => r.json());
      setHistory(h.runs || []);
    } catch (err: any) {
      setStageError(err.message || "Ingestion staging failed.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-blue-200 dark:border-blue-900 bg-blue-50/70 dark:bg-blue-950/30 px-4 py-3 text-xs text-blue-950 dark:text-blue-200">
        All exports preserve active native currency isolation (<strong>{filters.currency}</strong>) and originate
        strictly from verified BDA-495 PySpark Parquet &amp; report outputs.
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
        {catalog.map((r) => (
          <div
            key={r.id}
            className="ts-card-link rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5 flex flex-col justify-between gap-4"
          >
            <div>
              <h2 className="text-[15px] font-medium text-[var(--p-ink)]">{r.title}</h2>
              <p className="text-[13px] text-[var(--p-muted)] mt-1">{r.description}</p>
            </div>
            <div className="flex flex-wrap gap-2">
              <a
                href={`${API_BASE}/reports/export/${r.id}?format=csv&currency=${encodeURIComponent(filters.currency)}`}
                download
                className="ts-btn inline-flex items-center gap-1.5 min-h-[38px] px-3 rounded-[4px] text-[13px] font-medium border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)] hover:bg-[var(--p-surface-2)]"
              >
                <Download className="w-3.5 h-3.5" /> CSV
              </a>
              <a
                href={`${API_BASE}/reports/export/${r.id}?format=xlsx&currency=${encodeURIComponent(filters.currency)}`}
                download
                className="ts-btn inline-flex items-center gap-1.5 min-h-[38px] px-3 rounded-[4px] text-[13px] font-medium border border-[var(--p-accent)] text-[var(--p-accent)] hover:bg-sage-50 dark:hover:bg-charcoal-800"
              >
                <FileSpreadsheet className="w-3.5 h-3.5" /> Excel
              </a>
              <a
                href={`${API_BASE}/reports/export/${r.id}?format=pdf&currency=${encodeURIComponent(filters.currency)}`}
                download
                className="ts-btn inline-flex items-center gap-1.5 min-h-[38px] px-3 rounded-[4px] text-[13px] font-medium border border-[var(--p-hairline-strong)] text-[#9b2c2c] dark:text-[#e57373] hover:bg-[var(--p-surface-2)]"
              >
                <FileText className="w-3.5 h-3.5" /> PDF
              </a>
            </div>
          </div>
        ))}
      </div>

      {/* Automated Non-Destructive IATI Ingestion Staging Panel */}
      <section className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4">
        <div>
          <h2 className="text-sm font-bold">Incremental IATI Data Ingestion &amp; Change Detection (Analyst/Admin RBAC)</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Validates incoming IATI CSV batches, detects added vs. modified identifiers via SHA-256 hashing, and
            archives immutable snapshots without modifying raw source CSVs.
          </p>
        </div>

        <form onSubmit={handleStageUpload} className="flex flex-wrap items-center gap-3 text-xs">
          <select
            aria-label="Dataset type"
            value={datasetType}
            onChange={(e) => setDatasetType(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800"
          >
            <option value="activity">activity</option>
            <option value="budgets">budgets</option>
            <option value="transactions">transactions</option>
          </select>
          <input
            type="file"
            accept=".csv"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="text-xs"
          />
          <button
            type="submit"
            disabled={!file}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-blue-600 text-white font-semibold disabled:opacity-40"
          >
            <Upload className="w-3.5 h-3.5" /> Validate &amp; Stage Snapshot
          </button>
        </form>

        {stageError && (
          <div className="text-xs text-rose-600 dark:text-rose-400 bg-rose-50 dark:bg-rose-950/30 border border-rose-200 dark:border-rose-900 rounded-lg p-3">
            {stageError} (Requires Analyst or Admin sign-in via top bar Account modal)
          </div>
        )}

        {stageResult && (
          <pre className="text-[11px] bg-slate-50 dark:bg-slate-950 p-3 rounded-lg border border-slate-200 dark:border-slate-800 overflow-x-auto">
            {JSON.stringify(stageResult, null, 2)}
          </pre>
        )}

        {history.length > 0 && (
          <div className="text-xs space-y-1">
            <div className="font-semibold">Recent Ingestion Runs ({history.length}):</div>
            {history.slice(0, 5).map((h) => (
              <div key={h.run_id} className="font-mono text-[11px] text-slate-600 dark:text-slate-400">
                {h.run_id} · {h.dataset_type} · added={h.added_identifiers}, modified={h.modified_identifiers},
                rejected={h.rejected_rows}
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};
