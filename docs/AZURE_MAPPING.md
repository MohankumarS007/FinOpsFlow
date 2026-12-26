# Azure to FOCUS Mapping

Source: `data/raw/azure/azure.csv`
Output: `data/processed/focus/azure_focus.parquet`

## Mapping

- `SubscriptionId` maps to `BillingAccountId`.
- Azure has no usage-subaccount field in the source, so `SubAccountId` is `Not Applicable`.
- `BillingDate` maps to month start/end for the billing period.
- Each Azure date is represented as a one-day charge period (`BillingDate` to `BillingDate + 1 day`)
  because the synthetic source does not provide separate charge start/end timestamps.
- `MeterCategory` maps to `ServiceCategory`, while `ServiceName` maps to `ServiceName`.
- `ResourceId`, `ResourceLocation`, `Quantity`, `UnitOfMeasure`, and `Currency` map directly.
- `business_unit` is preserved as project metadata.

## Cost rule

Azure `PreTaxCost` maps to both `EffectiveCost` and `BilledCost`. The synthetic source provides
no separate Azure invoice or reservation-adjustment field, so this is the consistent cost measure.

## Validation

The Azure transformation produced 993,600 valid rows and 0 rejected rows. The Azure raw-to-FOCUS
effective-cost total reconciled to $1,630,769.01.
## DuckDB-based Azure FOCUS Transformation

An alternative Azure transformation has been implemented using
DuckDB to support environments where PyArrow is unavailable.

### Implementation files

- `scripts/azure_focus_duckdb.py`
- `scripts/audit_focus.py`
- `tests/test_azure_focus.py`

### Features

- Supports CSV and Parquet input.
- Configurable input and output paths.
- Explicit service category mapping.
- Compatible with the existing 19-column project FOCUS schema.
- Six-decimal cost precision using DECIMAL(18,6).
- Row count and cost reconciliation.
- Invalid record detection.
- PASS/FAIL validation reporting.

### Azure Service Category Mapping

| Azure Service | FOCUS ServiceCategory |
|---|---|
| Virtual Machines | Compute |
| Azure Functions | Compute |
| SQL Database | Database |
| Blob Storage | Storage |
| Virtual Network | Networking |
| Azure CDN | Networking |

The singular `Database` category is retained for compatibility
with the existing AWS transformation.

### Run the Azure Transformation

```bash
python scripts/azure_focus_duckdb.py
```

Custom input and output paths:

```bash
python scripts/azure_focus_duckdb.py --input data/processed/azure/azure.parquet --output data/processed/focus/azure_focus_duckdb.parquet
```

### Azure Validation Results

| Metric | Result |
|---|---:|
| Source rows | 993,600 |
| Transformed rows | 993,600 |
| Invalid rows | 0 |
| Source cost | 1630769.007634 |
| EffectiveCost | 1630769.007634 |
| BilledCost | 1630769.007634 |
| Validation checks | 5/5 passed |
| Final result | PASS |

### Cross-Cloud FOCUS Audit

The audit compares AWS and Azure normalized datasets,
including column names, data types, sample records,
row counts, cost totals and data quality.

```bash
python scripts/audit_focus.py --aws data/processed/focus/aws_focus.parquet --azure data/processed/focus/azure_focus_duckdb.parquet
```

For local testing, a separate AWS audit dataset was generated
using the existing AWS mapping rules and the processed AWS
source dataset.

The audit was executed against this local AWS test dataset.

### Cross-Cloud Audit Results

| Metric | AWS | Azure |
|---|---:|---:|
| Rows | 993,600 | 993,600 |
| FOCUS columns | 19 | 19 |
| Invalid rows | 0 | 0 |
| BilledCost | 975434.867855 | 1630769.007634 |
| EffectiveCost | 1368554.574451 | 1630769.007634 |

- Combined records: 1,987,200
- Matching schema columns: 19/19
- Audit validation checks: 10/10 passed
- Final audit result: PASS

### Automated Testing

```bash
python -m unittest discover -s tests -p "test_azure_focus.py" -v
```

Test coverage includes:

- Row count preservation
- Service category mapping
- Cost preservation
- Billing and charge dates
- FOCUS schema compatibility
- Negative cost rejection
- Unknown service rejection
- Empty dataset rejection
- Parquet input support
- Audit schema mismatch detection

Result: 10/10 tests passed in 1.075 seconds.

### Compatibility and Limitations

The DuckDB implementation was introduced because Windows
Application Control blocked the PyArrow compiled library.

The original PyArrow transformation remains unchanged.
The new implementation preserves the team's existing schema
and uses a separate output file.

The original PyArrow-based tests were not rerun in this
environment. The AWS audit test dataset is not a replacement
for the team's official AWS transformation output.

Generated datasets are excluded from the Git commit.
