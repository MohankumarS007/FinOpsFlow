# FinOpsFlow

FinOpsFlow is a local cloud billing analytics project for synthetic AWS and Azure cost data.
It generates source CSVs, converts them to typed Parquet files, creates DuckDB views, runs
baseline cost aggregations, and validates CSV/Parquet/database consistency.

## Technology

- Python
- Pandas
- PyArrow
- DuckDB
- SQL
- Parquet

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Generate and ingest data

```powershell
python pipeline/generate_azure.py --rows 1000000
python pipeline/generate_aws.py --rows 1000000 --seed 42 --out data/aws.parquet --csv-out data/aws.csv
python pipeline/ingest.py --provider both
```

To scale the AWS dataset:

```powershell
python pipeline/generate_aws.py --rows 1000000 --csv-out data/aws.csv
```

## Build DuckDB views and run analytics

```powershell
python db/setup_views.py
python db/run_aggregations.py
python db/benchmark_monthly.py
python db/explain_demo.py
```

The database is [db/finopsflow.duckdb](db/finopsflow.duckdb). Views:

- `aws_billing`
- `azure_billing`

## Validation

```powershell
python pipeline/validate_week1.py
python pipeline/validate_aws.py
python pipeline/validate_azure_full.py
```

The consolidated validator checks raw/Parquet row counts, numeric fields, missing values,
timestamp/date validity, DuckDB view counts, and source/database cost totals.

## Documentation

- [AWS schema](AWS_SCHEMA.md)
- [Azure schema](docs/AZURE_SCHEMA.md)
- [Data ingestion](docs/data_ingestion.md)
- [OLAP notes](docs/olap_notes.md)
- [Week 1 completion report](docs/WEEK1_COMPLETION_REPORT.md)
