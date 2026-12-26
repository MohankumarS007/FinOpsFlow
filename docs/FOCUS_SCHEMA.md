# FOCUS 1.0 Standardized Schema

The standardized dataset is based on the published FinOps Open Cost and Usage Specification (FOCUS) 1.0.
The reference is https://focus.finops.org/docs/specification/v1-0/ and the column library is
https://focus.finops.org/docs/column-library/.

The AWS and Azure Parquet outputs use one identical Arrow schema. `CloudProvider` and `business_unit`
are project metadata; they are not presented as replacements for official FOCUS definitions.

| Field | FOCUS meaning | Arrow type | AWS source | Azure source |
|---|---|---|---|---|
| CloudProvider | Project provider identifier | string | Constant `AWS` | Constant `Azure` |
| BillingAccountId | Account responsible for the billing | string | `bill/PayerAccountId` | `SubscriptionId` |
| SubAccountId | Usage account or subscription sub-account | string | `lineItem/UsageAccountId` | `Not Applicable` |
| BillingPeriodStart | Start of billing period | timestamp(us) | `bill/BillingPeriodStartDate` | Month start of `BillingDate` |
| BillingPeriodEnd | End of billing period | timestamp(us) | Month end of billing period | Month end of billing period |
| ChargePeriodStart | Start of a charge/usage interval | timestamp(us) | `lineItem/UsageStartDate` | `BillingDate` |
| ChargePeriodEnd | End of a charge/usage interval | timestamp(us) | `lineItem/UsageEndDate` | Billing date + 1 day |
| ChargeCategory | Type of charge | string | Constant `Usage` | Constant `Usage` |
| ChargeDescription | Description of usage | string | `lineItem/UsageType` | `MeterCategory` |
| ServiceName | Cloud service name | string | `lineItem/ProductCode` | `ServiceName` |
| ServiceCategory | Logical service category | string | AWS product-code mapping | Azure `MeterCategory` |
| ResourceId | Metered resource identifier | string | `lineItem/ResourceId` | `ResourceId` |
| Region | Resource location | string | `product/region` | `ResourceLocation` |
| ConsumedQuantity | Quantity consumed | float64 | `lineItem/UsageAmount` | `Quantity` |
| ConsumedUnit | Unit of consumption | string | `pricing/unit` | `UnitOfMeasure` |
| EffectiveCost | Cost after applicable charges/discounts | decimal128(18,6) | Reservation-aware rule | `PreTaxCost` |
| BilledCost | Billed cost amount | decimal128(18,6) | `lineItem/UnblendedCost` | `PreTaxCost` |
| BillingCurrency | Currency of billed amount | string | `lineItem/CurrencyCode` | `Currency` |
| business_unit | Project allocation metadata | string | `business_unit` | `business_unit` |

Null or invalid records are not silently discarded. The transformations write valid records to provider
FOCUS Parquets and write invalid required-field, date, quantity, cost, currency, or resource records to
`data/processed/focus/*_rejected.csv`.
