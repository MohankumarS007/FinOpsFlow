import argparse
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from focus_schema import FOCUS_SCHEMA, decimal6


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "aws" / "aws.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "focus" / "aws_focus.parquet"
REJECTED_FILE = PROJECT_ROOT / "data" / "processed" / "focus" / "aws_rejected.csv"

SERVICE_CATEGORIES = {
    "AmazonEC2": "Compute",
    "AmazonRDS": "Database",
    "AmazonS3": "Storage",
    "AWSLambda": "Compute",
    "AmazonVPC": "Networking",
    "AmazonCloudFront": "Networking",
}


def transform(rows=1000000):
    source = pd.read_csv(RAW_FILE, dtype=str)
    required = [
        "bill/BillingPeriodStartDate",
        "lineItem/UsageStartDate",
        "lineItem/UsageEndDate",
        "bill/PayerAccountId",
        "lineItem/UsageAccountId",
        "lineItem/ProductCode",
        "lineItem/UsageType",
        "lineItem/ResourceId",
        "product/region",
        "lineItem/LineItemType",
        "lineItem/UsageAmount",
        "pricing/unit",
        "lineItem/UnblendedCost",
        "reservation/EffectiveCost",
        "lineItem/CurrencyCode",
        "business_unit",
    ]
    missing = [column for column in required if column not in source.columns]
    if missing:
        raise ValueError(f"AWS source is missing required columns: {missing}")

    for column in [
        "bill/BillingPeriodStartDate",
        "lineItem/UsageStartDate",
        "lineItem/UsageEndDate",
    ]:
        source[column] = pd.to_datetime(source[column], errors="coerce")

    for column in [
        "lineItem/UsageAmount",
        "lineItem/UnblendedCost",
        "reservation/EffectiveCost",
    ]:
        source[column] = pd.to_numeric(source[column], errors="coerce")

    discounted = source["lineItem/LineItemType"].eq("DiscountedUsage")
    effective = source["lineItem/UnblendedCost"].where(
        ~discounted,
        source["reservation/EffectiveCost"],
    )

    billing_start = source["bill/BillingPeriodStartDate"]
    charge_start = source["lineItem/UsageStartDate"]
    charge_end = source["lineItem/UsageEndDate"]
    billing_end = billing_start.dt.to_period("M").dt.to_timestamp(how="end")

    focus = pd.DataFrame({
        "CloudProvider": "AWS",
        "BillingAccountId": source["bill/PayerAccountId"].fillna(""),
        "SubAccountId": source["lineItem/UsageAccountId"].fillna(""),
        "BillingPeriodStart": billing_start,
        "BillingPeriodEnd": billing_end,
        "ChargePeriodStart": charge_start,
        "ChargePeriodEnd": charge_end,
        "ChargeCategory": "Usage",
        "ChargeDescription": source["lineItem/UsageType"].fillna(""),
        "ServiceName": source["lineItem/ProductCode"].fillna("Unknown"),
        "ServiceCategory": source["lineItem/ProductCode"].map(SERVICE_CATEGORIES).fillna("Other"),
        "ResourceId": source["lineItem/ResourceId"].fillna(""),
        "Region": source["product/region"].fillna(""),
        "ConsumedQuantity": source["lineItem/UsageAmount"],
        "ConsumedUnit": source["pricing/unit"].fillna(""),
        "EffectiveCost": effective.map(decimal6),
        "BilledCost": source["lineItem/UnblendedCost"].map(decimal6),
        "BillingCurrency": source["lineItem/CurrencyCode"].fillna(""),
        "business_unit": source["business_unit"].fillna(""),
    })

    invalid = (
        focus["BillingAccountId"].eq("")
        | focus["SubAccountId"].eq("")
        | focus["BillingPeriodStart"].isna()
        | focus["BillingPeriodEnd"].isna()
        | focus["ChargePeriodStart"].isna()
        | focus["ChargePeriodEnd"].isna()
        | focus["ChargePeriodEnd"].lt(focus["ChargePeriodStart"])
        | focus["ConsumedQuantity"].isna()
        | focus["ConsumedQuantity"].lt(0)
        | focus["EffectiveCost"].isna()
        | effective.lt(0)
        | focus["BillingCurrency"].eq("")
        | focus["ResourceId"].eq("")
    )

    rejected = focus.loc[invalid].copy()
    rejected["RejectionReason"] = "Invalid required field, date, quantity, cost, currency, or resource ID"
    valid = focus.loc[~invalid].copy()

    valid = valid[FOCUS_SCHEMA.names]
    table = pa.Table.from_pandas(valid, schema=FOCUS_SCHEMA, preserve_index=False)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, OUTPUT_FILE)

    if len(rejected):
        rejected.to_csv(REJECTED_FILE, index=False)
    elif REJECTED_FILE.exists():
        REJECTED_FILE.unlink()

    result = pq.read_table(OUTPUT_FILE)
    if result.num_rows != len(valid):
        raise ValueError("AWS FOCUS row count mismatch")
    if not result.schema.equals(FOCUS_SCHEMA, check_metadata=False):
        raise ValueError("AWS FOCUS schema mismatch")

    print(f"AWS FOCUS rows: {len(valid):,}")
    print(f"AWS FOCUS rejected: {len(rejected):,}")
    print(f"AWS EffectiveCost: ${float(valid['EffectiveCost'].sum()):,.2f}")
    print(f"AWS FOCUS output: {OUTPUT_FILE}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=1000000)
    args = parser.parse_args()
    transform(args.rows)
