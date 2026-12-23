# Mock AWS Cost & Usage Report (CUR): schema guide

Owner: Member 1 | Generator: `scripts/generate_aws.py`
| Outputs: `data/raw/aws/aws.csv`, `data/processed/aws/aws.parquet`

All data is fake. Account IDs, resource IDs and prices are invented. One row = one hour of usage for one resource (a row may stand for several instances, so `UsageAmount` can be larger than 1 hour).

## Columns

| Column | Type | Example | Meaning |
|---|---|---|---|
| `bill/BillingPeriodStartDate` | timestamp | 2026-01-01 | First day of the bill's month |
| `lineItem/UsageStartDate` | timestamp | 2026-01-01 00:00 | Start of the usage hour |
| `lineItem/UsageEndDate` | timestamp | 2026-01-01 01:00 | End of the usage hour |
| `bill/PayerAccountId` | string | 482910557301 | Account that pays the bill |
| `lineItem/UsageAccountId` | string | 715502839146 | Account that used the service (3 accounts) |
| `lineItem/ProductCode` | string | AmazonEC2 | Service: AmazonEC2, AmazonRDS, AmazonS3, AWSLambda, AmazonVPC, AmazonCloudFront |
| `lineItem/UsageType` | string | BoxUsage:m5.large | What exactly was used |
| `lineItem/ResourceId` | string | i-01ca76d1b318fbcbc | The thing rented (60 resources) |
| `product/region` | string | us-east-1 | Data centre region |
| `lineItem/LineItemType` | string | Usage | `Usage` (pay-as-you-go) or `DiscountedUsage` (covered by a reservation) |
| `lineItem/UsageAmount` | double | 45.2 | Quantity used, in `pricing/unit` |
| `pricing/unit` | string | Hrs | Hrs, GB-Mo, GB, Lambda-GB-Second |
| `lineItem/UnblendedRate` | double | 0.096 | Price per unit |
| `lineItem/UnblendedCost` | double | 4.34 | UsageAmount x UnblendedRate. **0 for DiscountedUsage** |
| `lineItem/BlendedCost` | double | 4.35 | Unblended cost with +/-3% noise (real blended rates average across accounts) |
| `reservation/EffectiveCost` | double | 2.60 | For DiscountedUsage: cost after the reservation discount (60% of on-demand). 0 otherwise |
| `lineItem/CurrencyCode` | string | USD | Always USD |
| `business_unit` | string | Platform | Team tag: Platform, Product, Data (stands in for the real `resourceTags/user:business_unit`) |

## Rules the next member needs

- Real cost of a row: if `LineItemType = 'DiscountedUsage'` use `reservation/EffectiveCost`, otherwise `lineItem/UnblendedCost`.
- FOCUS mapping: `UnblendedCost` -> `BilledCost`, the rule above -> `EffectiveCost`.

## What is planted for testing

| What | When | Resource |
|---|---|---|
| 5x cost for one day | 11 Apr, 11 May, 20 Jun 2026 | 3 resources (one EC2, one RDS, one S3) |
| Compute (EC2, Lambda) costs 1.4x | from 31 May 2026 | all compute resources |

## Not modelled (real CUR has these)

Savings plans, taxes and credits, fee line items, 300+ other columns, and real hourly usage patterns.

## How to scale

    python scripts/generate_aws.py --rows 10800      # smallest (1 row per resource per day)
    python scripts/generate_aws.py --rows 1000000
    python scripts/generate_aws.py --rows 10000000
    python scripts/generate_aws.py --rows 1000 --days 15   # about 1,000 rows for quick checks

Measured on the build machine:

| Requested | Actual rows | File size | Time |
|---|---|---|---|
| 100,000 | 97,200 | 3 MB | 0.2 s |
| 1,000,000 | 993,600 | 26 MB | 1.5 s |
| 10,000,000 | 9,990,000 | 255 MB | 14.5 s |

Rows are rounded down to a whole number per resource per day. Use `--seed` for different data; the same seed gives the same data.
