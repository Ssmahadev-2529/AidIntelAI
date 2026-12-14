# BDA-495 PySpark Performance Optimization Report

**Engine:** Apache PySpark `4.3.0` (`local[4]`, `spark.driver.memory=6g`, `spark.sql.adaptive.enabled=true`)  
**Benchmark Script:** `src/spark_performance_lab.py`  
**Measured Telemetry Source:** Live Spark UI JSON REST `/api/v1/applications/{id}/stages` + JVM `QueryExecution.toRdd().getNumPartitions()` + on-disk Parquet/CSV sizes (`output/spark_benchmark/spark_benchmarks.json`).

---

## 1. Storage & Compression Footprint (CSV vs. Column-Pruned Snappy Parquet)

| Dataset | Raw CSV Size | Clean Parquet Size | Compression Ratio |
|---|---:|---:|---:|
| `Budgets` (`63,169` raw rows -> `62,465` clean rows) | `1,294,652,371 B` (`~1.21 GB`) | `1,790,546 B` (`~1.71 MB`) | **723.05x** |
| `Transactions` (`60,772` raw rows -> `59,931` clean rows) | `922,823,608 B` (`~880.1 MB`) | `4,386,518 B` (`~4.18 MB`) | **210.38x** |

---

## 2. Measured Spark Experiment Results (18 Real Runs)

### Experiment 1 — Partition Counts (`Transactions` Repartition & Aggregation)
- `partitions=1`: `2,723.09 ms` (3 stages, `619,516 B` shuffle write)
- `partitions=4`: `478.25 ms` (3 stages, `591,846 B` shuffle write)
- **`partitions=8`**: **`413.59 ms`** (fastest, **6.58x faster than 1 partition**, `586,603 B` shuffle write)
- `partitions=16`: `624.31 ms` (3 stages, `586,580 B` shuffle write)
- `partitions=32`: `539.68 ms` (3 stages, `586,813 B` shuffle write — over-partitioning adds scheduling overhead on 4 cores)

### Experiment 2 — `repartition()` vs. `coalesce()` (16 -> 2 Partitions)
- `repartition(16->2)`: `635.31 ms` (`386,021 B` shuffle write, 6 stages)
- **`coalesce(16->2)`**: **`428.18 ms`** (**32.6% speedup** by avoiding wide exchange prior to partial aggregation)

### Experiment 3 — Caching & Persistence Across 3 Iterative Actions
- `uncached_recompute`: `1,454.72 ms` (`15` stages, `11,110 B` shuffle write)
- `cache_MEMORY_AND_DISK`: `1,448.72 ms` (`14` stages)
- **`persist_MEMORY_ONLY`**: **`886.59 ms`** (**39.1% faster than uncached**, `14` stages)

### Experiment 4 — Broadcast Join vs. Shuffle SortMerge Join (`Budgets` ⋈ `Activity`)
- **`BroadcastHashJoin`**: **`452.79 ms`**, **`16,557 B` shuffle write**, **`4` stages**
- `SortMergeShuffleJoin` (`autoBroadcastJoinThreshold=-1`): `911.01 ms`, **`899,256 B` shuffle write**, `9` stages
- **Observation**: Broadcasting the small `clean/activity` table cuts execution time by **2.01x**, cuts Spark stages by **55.6%**, and shrinks shuffle bytes written by **54.3x**!

### Experiment 5 — `spark.sql.shuffle.partitions` (`4` vs `16` vs `64` vs `200`)
- `shuffle.partitions=4`: `355.16 ms` (`35,188 B` shuffle write)
- **`shuffle.partitions=16`**: **`330.72 ms`** (`43,211 B` shuffle write — best balance for `local[4]`)
- `shuffle.partitions=64`: `415.47 ms` (`64,709 B` shuffle write)
- `shuffle.partitions=200` (Spark legacy default): `605.95 ms` (`102,246 B` shuffle write — **1.83x slower** due to tiny-task overhead)

### Experiment 6 — Column-Pruned Snappy Parquet vs. Raw CSV Read (`Budgets.csv`)
- **`Parquet (Column-Pruned)`**: **`350.56 ms`** (`3,069 B` shuffle write)
- `Raw CSV (Budgets.csv)`: `4,553.25 ms` (`1,514 B` shuffle write)
- **Observation**: Reading Snappy Parquet with column pruning yields a **12.99x wall-clock speedup** over row-wise CSV text scanning.

---

## 3. Reproducibility Command
```powershell
cd D:\Myprojects\BDA495
$env:PYTHONPATH = "D:\Myprojects\BDA495"
C:\Users\ssmah\.venvs\bda495\Scripts\python.exe -m src.spark_performance_lab
```
