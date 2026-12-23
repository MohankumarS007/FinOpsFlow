# FinOpsFlow Data Ingestion

The ingestion pipeline converts the synthetic provider CSVs into typed Parquet files while
retaining AWS and Azure source-specific column names.

## Inputs and outputs

| Provider | CSV input | Parquet output | Rows |
|---|---|---|---:|
| AWS | `data/raw/aws/aws.csv` | `data/processed/aws/aws.parquet` | 993,600 |
| Azure | `data/raw/azure/azure.csv` | `data/processed/azure/azure.parquet` | 993,600 |

AWS generation requests one million rows but rounds down to complete resource/day batches.

## Generate data and ingest

```powershell
python scripts/generate_aws.py --rows 1000000 --seed 42
python scripts/generate_azure.py --rows 1000000
python scripts/ingest_aws.py
python scripts/ingest_azure.py
```

Ingestion enforces the provider-specific PyArrow schemas, parses timestamps and dates, converts
numeric fields, and verifies the output row count and Parquet schema.

## Validate

```powershell
python scripts/validate_aws.py
python scripts/validate_azure.py
python scripts/validate_data.py
```

The consolidated validator checks CSV-to-Parquet row counts and numeric fields, missing values,
date/time validity, DuckDB view counts, and provider cost totals.

AWS schema details are in [AWS_SCHEMA.md](./AWS_SCHEMA.md); Azure schema details are in
[AZURE_SCHEMA.md](./AZURE_SCHEMA.md).
