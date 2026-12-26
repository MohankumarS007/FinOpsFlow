# Week 2 Completion Report

## Objective status

| Objective | Status |
|---|---|
| FOCUS 1.0 schema standardization | COMPLETED |
| AWS FOCUS transformation | COMPLETED |
| Azure FOCUS transformation | COMPLETED |
| Standardized Parquet datasets | COMPLETED |
| AWS/Azure schema compatibility | COMPLETED |
| Unified Parquet dataset | COMPLETED |
| DuckDB integration | COMPLETED |
| Analytical SQL queries | COMPLETED |
| dbt with DuckDB | COMPLETED |
| dbt staging/intermediate/mart models | COMPLETED |
| Day/account/service aggregations | COMPLETED |
| Data quality tests | COMPLETED |
| Script and output validation | COMPLETED |
| Performance measurements | COMPLETED |
| Documentation | COMPLETED |

## Implementation summary

Week 2 reuses the existing raw CSVs, provider Parquets, and DuckDB database. It adds identical
provider FOCUS schemas, AWS reservation-aware EffectiveCost logic, Azure PreTaxCost mapping,
unified Parquet output, DuckDB views, dbt models/tests, validation scripts, and benchmark tooling.

## Generated datasets

| Dataset | Rows | EffectiveCost |
|---|---:|---:|
| AWS FOCUS | 993,600 | $1,368,554.57 |
| Azure FOCUS | 993,600 | $1,630,769.01 |
| Unified FOCUS | 1,987,200 | $2,999,323.58 |

Provider and unified Parquet files are under `data/processed/focus/`.
No invalid provider records were generated, so no rejected-record CSV exists.

## Schema and cost validation

- AWS and Azure Arrow schemas match exactly.
- AWS raw and FOCUS row counts reconcile.
- Azure raw and FOCUS row counts reconcile.
- AWS source and FOCUS EffectiveCost totals reconcile.
- Azure source and FOCUS EffectiveCost totals reconcile.
- Unified cost reconciles to the AWS plus Azure totals.
- DuckDB unified view row count is 1,987,200.
- The duplicate-key candidate report found 9 exact repeated combinations under the provisional
  synthetic key. This is a warning for synthetic-repeat analysis, not a failed required-field test.

## DuckDB results

- Total cloud cost: $2,999,323.58
- AWS: $1,368,554.57
- Azure: $1,630,769.01
- June 2026 monthly total: $560,220.65
- Compute service category: $1,539,035.39

## dbt results

- dbt-core: 1.12.8
- dbt-duckdb: 1.12.0
- Connection debug: passed
- Models run: 6/6 passed
- Intermediate unified table: 1,987,200 rows
- Data tests: 11/11 passed

## Python and unit test results

- FOCUS validation: passed
- Unit tests: 5/5 passed

## Performance measurements

Measured on the build machine using DuckDB 1.987 million-row unified dataset, 5 warm runs,
single-thread benchmark mode.

| Benchmark | Minimum | Mean | Maximum | Result rows |
|---|---:|---:|---:|---:|
| Row count | 0.0022 s | 0.0023 s | 0.0027 s | 1 |
| Daily aggregation | 0.1154 s | 0.1166 s | 0.1177 s | 180 |
| Monthly aggregation | 0.2120 s | 0.2146 s | 0.2168 s | 6 |
| Account aggregation | 0.0970 s | 0.0979 s | 0.0986 s | 4 |
| Service-category aggregation | 0.0993 s | 0.1008 s | 0.1033 s | 4 |

This is DuckDB performance on a synthetic 1.987 million-row dataset. It is not a 10 million-row
ClickHouse benchmark, and no sub-second 10 million-row target is claimed.

## Problems encountered and resolutions

- dbt was not initially installed; dbt-duckdb and dbt-core were installed in the existing virtualenv.
- A source-reconciliation validator variable scope issue was found and corrected.
- Azure has no separate charge start/end fields, so the synthetic date is represented as a one-day charge period.

## Files created

- `scripts/focus_schema.py`
- `scripts/aws_focus_transform.py`
- `scripts/azure_focus_transform.py`
- `scripts/build_unified_focus.py`
- `scripts/validate_focus.py`
- `db/setup_focus_views.py`
- `db/run_focus_aggregations.py`
- `db/benchmark_focus.py`
- `sql/focus_aggregations.sql`
- `dbt_project/dbt_project.yml`
- `dbt_project/profiles.yml`
- `dbt_project/models/...`
- `docs/FOCUS_SCHEMA.md`
- `docs/AWS_MAPPING.md`
- `docs/AZURE_MAPPING.md`
- `docs/DATABASE_INTEGRATION.md`
- `docs/DBT_MODELS.md`
- `docs/WEEK2_COMPLETION_REPORT.md`
- `tests/test_focus_schema.py`

## Modified files

- `requirements.txt`
- `scripts/validate_focus.py`

## Limitations

- Source data is synthetic and not a real AWS/Azure export.
- Azure `SubAccountId` and `BillingPeriodEnd` require explicit assumptions because the source lacks the corresponding fields.
- AWS reservation cost handling is limited to the synthetic fields present in the project.
- Real FOCUS compliance would require additional validation of real provider exports.
