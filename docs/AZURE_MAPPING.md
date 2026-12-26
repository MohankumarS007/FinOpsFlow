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
