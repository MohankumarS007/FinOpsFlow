# FinOpsFlow Data Ingestion

The ingestion pipeline converts the synthetic provider CSVs into typed Parquet files while
retaining AWS and Azure source-specific column names.

## Inputs and outputs

| Provider | CSV input | Parquet output | Rows |
|---|---|---|---:|
| AWS | `data/aws.csv` | `data/aws.parquet` | 993,600 |
| Azure | `data/azure.csv` | `data/azure.parquet` | 993,600 |

AWS generation requests one million rows but rounds down to complete resource/day batches.

## Generate data and ingest

```powershell
python pipeline/generate_aws.py --rows 1000000 --seed 42 --out data/aws.parquet --csv-out data/aws.csv
python pipeline/generate_azure.py --rows 1000000
python pipeline/ingest.py --provider both
```

Ingestion enforces the provider-specific PyArrow schemas, parses timestamps and dates, converts
numeric fields, and verifies the output row count and Parquet schema.

## Validate

```powershell
python pipeline/validate_aws.py
python pipeline/validate_azure_full.py
python pipeline/validate_week1.py
```

The consolidated validator checks CSV-to-Parquet row counts and numeric fields, missing values,
date/time validity, DuckDB view counts, and provider cost totals.

AWS schema details are in [AWS_SCHEMA.md](../AWS_SCHEMA.md); Azure schema details are in
[AZURE_SCHEMA.md](./AZURE_SCHEMA.md).
