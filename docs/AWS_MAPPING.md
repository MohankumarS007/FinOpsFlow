# AWS to FOCUS Mapping

Source: `data/raw/aws/aws.csv`
Output: `data/processed/focus/aws_focus.parquet`

## Mapping

- Payer account maps to `BillingAccountId`; usage account maps to `SubAccountId`.
- AWS billing period start maps to `BillingPeriodStart`.
- AWS usage start/end maps to `ChargePeriodStart/ChargePeriodEnd`.
- Product code maps to `ServiceName`; the service-category map is EC2/Compute, RDS/Database,
  S3/Storage, Lambda/Compute, VPC/Networking, CloudFront/Networking.
- `UsageAmount` maps to `ConsumedQuantity`; `pricing/unit` maps to `ConsumedUnit`.
- Resource ID and region map directly.
- Currency maps directly.
- `business_unit` is preserved as project metadata.

## EffectiveCost rule

For synthetic AWS data:

- `lineItem/LineItemType = DiscountedUsage`: `EffectiveCost = reservation/EffectiveCost`
- All other rows: `EffectiveCost = lineItem/UnblendedCost`

The values are not added together, preventing double counting. `BilledCost` is populated from
`lineItem/UnblendedCost`; this preserves the project source cost field and is distinct from the
reservation-aware `EffectiveCost`.

## Validation

The AWS transformation produced 993,600 valid rows and 0 rejected rows. The AWS raw-to-FOCUS
effective-cost total reconciled to $1,368,554.57.
