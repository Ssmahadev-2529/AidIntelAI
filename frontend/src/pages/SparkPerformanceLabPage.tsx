import React, { useEffect, useState } from "react";
import { api } from "../services/api";
import type { SparkBenchmarkRow, SparkPerformanceResponse } from "../types/api";
import { KpiCard } from "../components/KpiCard";
import { PlotlyChart } from "../components/PlotlyChart";
import { DataTable, type ColumnDef } from "../components/DataTable";
import { ErrorState, LoadingState } from "../components/StateViews";

export const SparkPerformanceLabPage: React.FC = () => {
  const [data, setData] = useState<SparkPerformanceResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    api
      .getSparkPerformance()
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
  }, []);

  if (loading) return <LoadingState label="Loading PySpark 4.3.0 optimization benchmarks and Spark UI telemetry..." />;
  if (error) return <ErrorState message={error} />;
  if (!data || data.benchmarks.length === 0) return null;

  const byGroup = (g: string) => data.benchmarks.filter((b) => b.experiment_group === g);
  const partRuns = byGroup("1_partition_counts");
  const joinRuns = byGroup("4_broadcast_vs_shuffle_join");
  const cacheRuns = byGroup("3_cache_vs_persist");
  const ioRuns = byGroup("6_parquet_vs_csv");

  const bcast = joinRuns.find((r) => r.variant.includes("Broadcast"));
  const mergeJoin = joinRuns.find((r) => r.variant.includes("SortMerge"));
  const pq = ioRuns.find((r) => r.variant.includes("Parquet"));
  const rawCsv = ioRuns.find((r) => r.variant.includes("CSV"));
  const pqSpeedup = pq && rawCsv ? (rawCsv.execution_time_ms / Math.max(pq.execution_time_ms, 1)).toFixed(2) : "N/A";
  const joinSpeedup = bcast && mergeJoin ? (mergeJoin.execution_time_ms / Math.max(bcast.execution_time_ms, 1)).toFixed(2) : "N/A";

  const cols: ColumnDef<SparkBenchmarkRow>[] = [
    { key: "grp", header: "Experiment", render: (r) => <span className="font-mono text-[12px]">{r.experiment_group}</span> },
    { key: "var", header: "Configuration", render: (r) => <span className="font-medium">{r.variant}</span> },
    {
      key: "ms",
      header: "Exec Time (ms)",
      align: "right",
      render: (r) => <span className="font-mono font-semibold text-[var(--p-accent)]">{r.execution_time_ms.toFixed(2)}</span>,
    },
    { key: "parts", header: "Partitions", align: "right", render: (r) => r.num_partitions },
    { key: "stages", header: "Jobs / Stages", align: "right", render: (r) => `${r.spark_jobs} / ${r.spark_stages}` },
    {
      key: "shufW",
      header: "Shuffle Write",
      align: "right",
      render: (r) => <span className="font-mono">{(r.shuffle_write_bytes / 1024).toFixed(1)} KB</span>,
    },
    {
      key: "shufR",
      header: "Shuffle Read",
      align: "right",
      render: (r) => <span className="font-mono">{(r.shuffle_read_bytes / 1024).toFixed(1)} KB</span>,
    },
    {
      key: "mem",
      header: "Peak Exec Mem",
      align: "right",
      render: (r) => <span className="font-mono">{(r.peak_execution_memory_bytes / (1024 * 1024)).toFixed(1)} MB</span>,
    },
  ];

  return (
    <div className="space-y-6">
      <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] px-4 py-3 text-[13px] text-[var(--p-ink)]">
        <strong>Authentic Spark Execution Lab ({data.spark_version} · {data.spark_master}):</strong>{" "}
        {data.methodology_note} Driver memory: <span className="font-mono">{data.driver_memory}</span>.
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
        <KpiCard
          label="Parquet Compression (Budgets)"
          value={`${data.storage_footprint_bytes.parquet_compression_ratio_budgets}x`}
          subtitle="1.29 GB Raw CSV -> 1.79 MB Column-Pruned Snappy"
          accent="emerald"
        />
        <KpiCard
          label="Parquet vs CSV Read Speedup"
          value={`${pqSpeedup}x`}
          subtitle={pq && rawCsv ? `${pq.execution_time_ms} ms vs ${rawCsv.execution_time_ms} ms` : undefined}
          accent="blue"
        />
        <KpiCard
          label="Broadcast vs SortMerge Join"
          value={`${joinSpeedup}x`}
          subtitle={bcast && mergeJoin ? `${(bcast.shuffle_write_bytes / 1024).toFixed(1)} KB vs ${(mergeJoin.shuffle_write_bytes / 1024).toFixed(1)} KB shuffle` : undefined}
          accent="amber"
        />
        <KpiCard
          label="Measured Benchmark Runs"
          value={`${data.benchmarks.length} runs`}
          subtitle="Captured via Spark UI JSON /stages REST metrics"
          accent="slate"
        />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium text-[var(--p-ink)]">
            Partition Count Scaling (1 → 32 Partitions)
          </h2>
          <PlotlyChart
            height={300}
            data={[
              {
                type: "bar",
                name: "Execution Time (ms)",
                x: partRuns.map((r) => r.variant),
                y: partRuns.map((r) => r.execution_time_ms),
                marker: { color: "#2f5e4e" },
              },
            ]}
            layout={{ margin: { l: 56, r: 16, t: 12, b: 48 }, yaxis: { title: { text: "Milliseconds" } } }}
          />
        </div>

        <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5">
          <h2 className="text-[15px] font-medium text-[var(--p-ink)]">
            Join Strategy &amp; Cache Persistence Comparison
          </h2>
          <PlotlyChart
            height={300}
            data={[
              {
                type: "bar",
                name: "Execution Time (ms)",
                x: [...joinRuns, ...cacheRuns].map((r) => r.variant),
                y: [...joinRuns, ...cacheRuns].map((r) => r.execution_time_ms),
                marker: { color: ["#2f5e4e", "#9b2c2c", "#5a5955", "#b7791f", "#8fa68e"] },
              },
            ]}
            layout={{ margin: { l: 56, r: 16, t: 12, b: 84 }, yaxis: { title: { text: "Milliseconds" } } }}
          />
        </div>
      </div>

      <section className="space-y-3">
        <h2 className="text-[15px] font-medium text-[var(--p-ink)]">
          Full Spark Optimization Benchmark Matrix (Measured Runtime &amp; Shuffle Telemetry)
        </h2>
        <DataTable columns={cols} rows={data.benchmarks} rowKey={(r) => `${r.experiment_group}-${r.variant}`} />
      </section>
    </div>
  );
};
