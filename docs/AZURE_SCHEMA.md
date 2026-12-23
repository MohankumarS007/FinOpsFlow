# Synthetic Azure Billing Schema

Owner: Member 2 | Generator: `scripts/generate_azure.py`
| Outputs: `data/raw/azure/azure.csv` and `data/processed/azure/azure.parquet`

All values are synthetic. One row represents a billed Azure resource usage record.

| Column | Parquet type | Example |
|---|---|---|
| `SubscriptionId` | string | `sub-001` |
| `BillingDate` | date32 | `2026-01-01` |
| `ServiceName` | string | `Virtual Machines` |
| `MeterCategory` | string | `Compute` |
| `ResourceId` | string | `azure-resource-000` |
| `ResourceLocation` | string | `eastus` |
| `Quantity` | double | `4165.123456` |
| `UnitOfMeasure` | string | `Hours` |
| `UnitPrice` | decimal(18,6) | `0.096000` |
| `PreTaxCost` | decimal(18,6) | `399.851904` |
| `Currency` | string | `USD` |
| `business_unit` | string | `Platform` |

The cost metric for baseline Azure analysis is `PreTaxCost`.
The generator creates 180 days of usage and applies cost spikes and sustained
compute-cost increases for test scenarios.
