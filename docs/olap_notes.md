# FinOpsFlow OLAP Notes

DuckDB is a local columnar analytical database and does not require a database server.
It reads provider Parquet files directly through SQL views.

## Views

- `aws_billing` reads `data/processed/aws/aws.parquet`.
- `azure_billing` reads `data/processed/azure/azure.parquet`.

Create or refresh the views:

```powershell
python db/setup_views.py
```

## Baseline queries

Run:

```powershell
python db/run_aggregations.py
```

The SQL in `sql/baseline_queries.sql` covers provider totals, daily spend, account or
subscription spend, service spend, region or location spend, and business-unit spend.

## Verification

After view setup, run:

```powershell
python scripts/validate_data.py
```

This verifies view counts against Parquet rows and cost totals against source Parquet totals.