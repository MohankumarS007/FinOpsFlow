from decimal import Decimal
from pathlib import Path
import sys

import duckdb
import pandas as pd
import pyarrow.parquet as pq

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FOCUS_DIR = PROJECT_ROOT / "data" / "processed" / "focus"
AWS_FILE = FOCUS_DIR / "aws_focus.parquet"
AZURE_FILE = FOCUS_DIR / "azure_focus.parquet"
UNIFIED_FILE = FOCUS_DIR / "unified_focus.parquet"
DB_FILE = PROJECT_ROOT / "db" / "finopsflow.duckdb"

from focus_schema import FOCUS_SCHEMA


def check(condition, message):
    if not condition:
        print(f"FAIL: {message}")
        raise AssertionError(message)
    print(f"PASS: {message}")


def main():
    for path in (AWS_FILE, AZURE_FILE, UNIFIED_FILE):
        check(path.exists(), f"FOCUS output exists: {path.name}")

    aws = pd.read_parquet(AWS_FILE)
    azure = pd.read_parquet(AZURE_FILE)
    unified = pd.read_parquet(UNIFIED_FILE)

    for name, frame in (("AWS", aws), ("Azure", azure), ("Unified", unified)):
        check(list(frame.columns) == FOCUS_SCHEMA.names, f"{name} FOCUS column names match")
        check(len(frame) > 0, f"{name} FOCUS dataset is not empty")
        check(frame["EffectiveCost"].notna().all(), f"{name} EffectiveCost is populated")
        check(frame["BilledCost"].notna().all(), f"{name} BilledCost is populated")
        check(
            frame["EffectiveCost"].astype(str).map(Decimal).map(lambda value: value.is_finite()).all(),
            f"{name} EffectiveCost values are finite",
        )
        check(
            frame["EffectiveCost"].astype(str).map(Decimal).ge(0).all(),
            f"{name} EffectiveCost values are non-negative",
        )
        check(frame["BillingCurrency"].str.strip().ne("").all(), f"{name} currency is populated")
        check(frame["BillingAccountId"].str.strip().ne("").all(), f"{name} account ID is populated")
        check(frame["ChargePeriodStart"].notna().all(), f"{name} charge start dates are valid")
        check(frame["ChargePeriodEnd"].ge(frame["ChargePeriodStart"]).all(), f"{name} charge periods are ordered")

    check(list(aws.columns) == list(azure.columns), "AWS and Azure FOCUS schemas match")
    check(pq.read_schema(AWS_FILE).equals(FOCUS_SCHEMA, check_metadata=False), "AWS Arrow schema matches")
    check(pq.read_schema(AZURE_FILE).equals(FOCUS_SCHEMA, check_metadata=False), "Azure Arrow schema matches")
    check(len(unified) == len(aws) + len(azure), "Unified row count reconciles provider rows")
    check(set(unified["CloudProvider"]) == {"AWS", "Azure"}, "Unified providers are identified correctly")

    aws_total = Decimal(str(pq.read_table(AWS_FILE).column("EffectiveCost").to_pandas().sum()))
    azure_total = Decimal(str(pq.read_table(AZURE_FILE).column("EffectiveCost").to_pandas().sum()))
    unified_total = Decimal(str(pq.read_table(UNIFIED_FILE).column("EffectiveCost").to_pandas().sum()))

    aws_source = pd.read_csv(PROJECT_ROOT / "data" / "raw" / "aws" / "aws.csv")
    aws_source_effective = aws_source["lineItem/UnblendedCost"].astype(float)
    discounted = aws_source["lineItem/LineItemType"].eq("DiscountedUsage")
    aws_source_effective = aws_source_effective.where(
        ~discounted,
        aws_source["reservation/EffectiveCost"].astype(float),
    )
    aws_source_total = Decimal(str(aws_source_effective.sum()))
    azure_source = pd.read_csv(PROJECT_ROOT / "data" / "raw" / "azure" / "azure.csv")
    azure_source_total = Decimal(str(azure_source["PreTaxCost"].astype(float).sum()))

    check(len(aws_source) == len(aws), "AWS raw and FOCUS row counts reconcile")
    check(len(azure_source) == len(azure), "Azure raw and FOCUS row counts reconcile")
    check(abs(aws_source_total - aws_total) < Decimal("0.01"), "AWS source and FOCUS EffectiveCost totals reconcile")
    check(abs(azure_source_total - azure_total) < Decimal("0.01"), "Azure source and FOCUS EffectiveCost totals reconcile")

    duplicate_columns = [
        "CloudProvider", "BillingAccountId", "SubAccountId", "ChargePeriodStart",
        "ChargePeriodEnd", "ServiceName", "ResourceId", "ConsumedQuantity",
        "ConsumedUnit", "EffectiveCost",
    ]
    duplicate_count = int(unified.duplicated(subset=duplicate_columns).sum())
    print(f"Duplicate FOCUS key candidates: {duplicate_count:,}")
    check(abs(unified_total - (aws_total + azure_total)) < Decimal("0.01"), "Unified cost reconciles provider totals")

    con = duckdb.connect(str(DB_FILE))
    db_count = con.execute("SELECT COUNT(*) FROM focus_unified").fetchone()[0]
    check(db_count == len(unified), "DuckDB unified view row count matches Parquet")
    con.close()

    print("\nFOCUS validation summary")
    print(f"AWS rows: {len(aws):,}; EffectiveCost: ${aws_total:,.2f}")
    print(f"Azure rows: {len(azure):,}; EffectiveCost: ${azure_total:,.2f}")
    print(f"Unified rows: {len(unified):,}; EffectiveCost: ${unified_total:,.2f}")


if __name__ == "__main__":
    main()
