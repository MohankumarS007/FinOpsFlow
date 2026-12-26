# DuckDB Database Integration

The existing `db/finopsflow.duckdb` database is reused. It now contains three FOCUS views:

- `focus_aws`: AWS FOCUS Parquet
- `focus_azure`: Azure FOCUS Parquet
- `focus_unified`: combined AWS and Azure FOCUS Parquet

Setup is provided by `db/setup_focus_views.py`.

## Unified dataset

`data/processed/focus/unified_focus.parquet` contains 1,987,200 rows:

- AWS: 993,600
- Azure: 993,600
- Unified EffectiveCost: $2,999,323.58

Analytical SQL is in `sql/focus_aggregations.sql`. It covers total cost, daily cost, monthly cost,
cost by account, service category, provider, region, and AWS-versus-Azure totals.

## Actual aggregation results

- Total: $2,999,323.58
- AWS: $1,368,554.57
- Azure: $1,630,769.01
- Highest monthly total: $560,220.65 in June 2026
- Highest service category: Compute at $1,539,035.39

Run:

```powershell
python db/setup_focus_views.py
python db/run_focus_aggregations.py
python db/benchmark_focus.py
```
