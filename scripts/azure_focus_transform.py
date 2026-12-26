import argparse
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from focus_schema import FOCUS_SCHEMA, decimal6


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "azure" / "azure.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "focus" / "azure_focus.parquet"
REJECTED_FILE = PROJECT_ROOT / "data" / "processed" / "focus" / "azure_rejected.csv"


def transform(rows=1000000):
    source = pd.read_csv(RAW_FILE, dtype=str)
    required = [
        "SubscriptionId",
        "BillingDate",
        "ServiceName",
        "MeterCategory",
        "ResourceId",
        "ResourceLocation",
        "Quantity",
        "UnitOfMeasure",
        "PreTaxCost",
        "Currency",
        "business_unit",
    ]
    missing = [column for column in required if column not in source.columns]
    if missing:
        raise ValueError(f"Azure source is missing required columns: {missing}")

    billing_date = pd.to_datetime(source["BillingDate"], errors="coerce")
    billing_start = billing_date.dt.to_period("M").dt.to_timestamp()
    billing_end = billing_date.dt.to_period("M").dt.to_timestamp(how="end")
    quantity = pd.to_numeric(source["Quantity"], errors="coerce")
    cost = pd.to_numeric(source["PreTaxCost"], errors="coerce")

    focus = pd.DataFrame({
        "CloudProvider": "Azure",
        "BillingAccountId": source["SubscriptionId"].fillna(""),
        "SubAccountId": "Not Applicable",
        "BillingPeriodStart": billing_start,
        "BillingPeriodEnd": billing_end,
        "ChargePeriodStart": billing_date,
        "ChargePeriodEnd": billing_date + pd.Timedelta(days=1),
        "ChargeCategory": "Usage",
        "ChargeDescription": source["MeterCategory"].fillna(""),
        "ServiceName": source["ServiceName"].fillna("Unknown"),
        "ServiceCategory": source["MeterCategory"].fillna("Other"),
        "ResourceId": source["ResourceId"].fillna(""),
        "Region": source["ResourceLocation"].fillna(""),
        "ConsumedQuantity": quantity,
        "ConsumedUnit": source["UnitOfMeasure"].fillna(""),
        "EffectiveCost": cost.map(decimal6),
        "BilledCost": cost.map(decimal6),
        "BillingCurrency": source["Currency"].fillna(""),
        "business_unit": source["business_unit"].fillna(""),
    })

    invalid = (
        focus["BillingAccountId"].eq("")
        | focus["BillingPeriodStart"].isna()
        | focus["BillingPeriodEnd"].isna()
        | focus["ChargePeriodStart"].isna()
        | focus["ChargePeriodEnd"].isna()
        | focus["ConsumedQuantity"].isna()
        | focus["ConsumedQuantity"].lt(0)
        | focus["EffectiveCost"].isna()
        | cost.lt(0)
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
        raise ValueError("Azure FOCUS row count mismatch")
    if not result.schema.equals(FOCUS_SCHEMA, check_metadata=False):
        raise ValueError("Azure FOCUS schema mismatch")

    print(f"Azure FOCUS rows: {len(valid):,}")
    print(f"Azure FOCUS rejected: {len(rejected):,}")
    print(f"Azure EffectiveCost: ${float(valid['EffectiveCost'].sum()):,.2f}")
    print(f"Azure FOCUS output: {OUTPUT_FILE}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=1000000)
    args = parser.parse_args()
    transform(args.rows)
