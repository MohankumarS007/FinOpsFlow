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

## Project layout

```text
data/
  raw/aws/              AWS source CSV
  raw/azure/            Azure source CSV
  processed/aws/       AWS typed Parquet
  processed/azure/     Azure typed Parquet
scripts/                Generators, ingestion, and validation
db/                     DuckDB database and OLAP runners
sql/                    Database setup and baseline queries
docs/                   Schemas, ingestion, OLAP, and completion report
tests/                  Focused ingestion tests
```

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Generate and ingest data

```powershell
python scripts/generate_azure.py --rows 1000000
python scripts/generate_aws.py --rows 1000000 --seed 42
python scripts/ingest_aws.py
python scripts/ingest_azure.py
```

To scale the AWS dataset:

```powershell
python scripts/generate_aws.py --rows 10000000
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
python scripts/validate_data.py
python scripts/validate_aws.py
python scripts/validate_azure.py
```

Source CSVs are under `data/raw/{aws,azure}/`; typed Parquet outputs are under
`data/processed/{aws,azure}/`. Generated AWS data and Parquet files are ignored by Git.
The consolidated validator checks raw/Parquet row counts, numeric fields, missing values,
timestamp/date validity, DuckDB view counts, and source/database cost totals.

Run the focused ingestion tests with:

```powershell
python -m unittest discover -s tests
```

## Week 2 FOCUS workflow

```powershell
python scripts/aws_focus_transform.py
python scripts/azure_focus_transform.py
python scripts/build_unified_focus.py
python db/setup_focus_views.py
python scripts/validate_focus.py
python db/run_focus_aggregations.py
python db/benchmark_focus.py
.\.venv\Scripts\dbt.exe run --project-dir dbt_project --profiles-dir dbt_project
.\.venv\Scripts\dbt.exe test --project-dir dbt_project --profiles-dir dbt_project
```

Week 2 documentation:

- [FOCUS schema](docs/FOCUS_SCHEMA.md)
- [AWS mapping](docs/AWS_MAPPING.md)
- [Azure mapping](docs/AZURE_MAPPING.md)
- [Database integration](docs/DATABASE_INTEGRATION.md)
- [dbt models](docs/DBT_MODELS.md)
- [Week 2 completion report](docs/WEEK2_COMPLETION_REPORT.md)

## Documentation

- [AWS schema](docs/AWS_SCHEMA.md)
- [Azure schema](docs/AZURE_SCHEMA.md)
- [Data ingestion](docs/data_ingestion.md)
- [OLAP notes](docs/olap_notes.md)
- [Week 1 completion report](docs/WEEK1_COMPLETION_REPORT.md)
