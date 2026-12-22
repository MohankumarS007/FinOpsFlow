# FinOpsFlow — Multi-Cloud Data Ingestion and Validation

## 1. Overview

The data ingestion pipeline supports synthetic cloud billing datasets from Microsoft Azure and Amazon Web Services (AWS).

The pipeline provides CSV-to-Parquet conversion, schema enforcement, data consistency checks and billing data validation for downstream analytics.

## 2. Dataset Summary

| Property | Azure | AWS |
|---|---|---|
| Total records tested | 993,600 | 900 |
| Total columns | 12 | 18 |
| File formats | CSV, Parquet | CSV, Parquet |
| Missing values | 0 | 0 |
| Validation status | Passed | Passed |

The AWS dataset is a small synthetic test dataset.

## 3. Project Files

- `pipeline/generate_azure.py` — Azure synthetic dataset generator.
- `generate_aws.py` — AWS synthetic CUR dataset generator.
- `pipeline/ingest.py` — Multi-cloud ingestion pipeline.
- `pipeline/validate_azure.py` — Azure dataset validation.
- `pipeline/validate_aws.py` — AWS dataset validation.
- `AWS_SCHEMA.md` — AWS schema documentation.

## 4. Dependencies

Install the project dependencies:

```bash
pip install -r requirements.txt
```

The ingestion and validation scripts use Pandas, NumPy and PyArrow.

## 5. Dataset Paths

### Azure

- Input: `data/azure.csv`
- Output: `data/azure.parquet`

### AWS

- Input: `data/test_aws.csv`
- Original Parquet: `data/test_aws.parquet`
- Ingested output: `data/ingested_aws.parquet`

The separate AWS ingestion output preserves the original generated dataset.

## 6. Running the Ingestion Pipeline

### Azure ingestion

```bash
python pipeline/ingest.py --provider azure
```

### AWS ingestion

```bash
python pipeline/ingest.py --provider aws
```

### Combined ingestion

```bash
python pipeline/ingest.py --provider both
```

Azure remains the default provider for backward compatibility.

The required input CSV files must exist before running ingestion.

## 7. Schema Enforcement

### Azure

- Explicit 12-column PyArrow schema.
- Billing dates stored as date32.
- Quantity stored as float64.
- Unit price and pre-tax cost stored as decimal128(18,6) to preserve billing precision.

### AWS

- Explicit 18-column PyArrow schema.
- Billing and usage timestamps stored with microsecond precision.
- Account identifiers and categorical fields stored as strings.
- Usage quantities, rates and costs stored as float64.

## 8. Dataset Validation

### Azure validation

```bash
python pipeline/validate_azure.py
```

Validation checks include:

- Row count consistency.
- Missing values.
- Schema consistency.
- Numerical values.
- Resource identifiers.
- Exact billing cost preservation.
- Currency validation.

### AWS validation

```bash
python pipeline/validate_aws.py
```

Validation checks include:

- File availability.
- Dataset structure and schema.
- Missing values.
- Billing periods and usage timestamps.
- Numerical validity.
- CSV and Parquet data consistency.
- Currency and business units.
- Line item types.
- Usage cost calculations.

AWS billing validation rules are specific to the synthetic dataset.

## 9. Testing Results

All local ingestion and dataset validation tests passed.

### Azure

- Records: 993,600
- Columns: 12
- Total synthetic billing cost: $1,630,769.01
- Validation: Passed

### AWS

- Records: 900
- Columns: 18
- Missing values: 0
- Validation: Passed

## 10. Downstream Integration

The validated Parquet datasets are prepared for downstream processing, cost analytics, anomaly detection and unit economics calculations.

Integration with downstream components should be verified by the respective team members.

## 11. Conclusion

The multi-cloud ingestion pipeline successfully converts Azure and AWS billing datasets into schema-enforced Parquet files. Local validation confirms structural consistency, data integrity and the implemented billing validation rules.