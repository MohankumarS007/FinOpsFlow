from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from ingest import AZURE_SCHEMA


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "azure"
AWS_DATA_DIR = PROJECT_ROOT / "data" / "processed" / "aws"

AZURE_FILE = DATA_DIR / "azure.parquet"
AWS_FILE = AWS_DATA_DIR / "aws.parquet"

EXPECTED_COLUMNS = [
    "SubscriptionId",
    "BillingDate",
    "ServiceName",
    "MeterCategory",
    "ResourceId",
    "ResourceLocation",
    "Quantity",
    "UnitOfMeasure",
    "UnitPrice",
    "PreTaxCost",
    "Currency",
    "business_unit",
]

NUMERIC_COLUMNS = ["Quantity", "UnitPrice", "PreTaxCost"]
TEXT_COLUMNS = [
    "SubscriptionId", "ServiceName", "MeterCategory", "ResourceId",
    "ResourceLocation", "UnitOfMeasure", "Currency", "business_unit",
]


def check(condition, message):
    if not condition:
        raise ValueError(f"FAILED: {message}")

    print(f"PASS: {message}")


def validate_azure():

    print("\n--- AZURE DATASET VALIDATION ---\n")

    check(AZURE_FILE.exists(), f"Parquet file exists ({AZURE_FILE.name})")

    df = pd.read_parquet(AZURE_FILE)

    print(f"\nTotal records: {len(df):,}")
    print(f"Total columns: {len(df.columns)}\n")

    check(len(df) > 0, "Dataset is not empty")

    check(
        list(df.columns) == EXPECTED_COLUMNS,
        "Azure column names match the schema"
    )

    check(
        pq.read_schema(AZURE_FILE).equals(AZURE_SCHEMA, check_metadata=False),
        "Azure column types match the schema"
    )

    check(
        df.isna().sum().sum() == 0,
        "No missing values"
    )

    for column in TEXT_COLUMNS:
        check(
            (df[column].astype(str).str.strip() != "").all(),
            f"{column} has no empty text"
        )

    dates = pd.to_datetime(df["BillingDate"])

    check(
        dates.notna().all(),
        "Billing dates are valid"
    )

    for column in NUMERIC_COLUMNS:

        values = df[column].astype(float)

        check(
            np.isfinite(values).all(),
            f"{column} contains finite values"
        )

        check(
            (values >= 0).all(),
            f"{column} contains no negative values"
        )

    check(
        df["Currency"].eq("USD").all(),
        "Currency is USD"
    )

    check(
        df["business_unit"].isin(
            ["Platform", "Product", "Data"]
        ).all(),
        "Business units are valid"
    )

    quantity = df["Quantity"].astype(float)
    price = df["UnitPrice"].astype(float)
    cost = df["PreTaxCost"].astype(float)

    check(
        np.allclose(quantity * price, cost, rtol=0, atol=1e-4),
        "Cost calculations are correct (Quantity x UnitPrice = PreTaxCost)"
    )

    if AWS_FILE.exists():
        aws_rows = pq.ParquetFile(AWS_FILE).metadata.num_rows

        if aws_rows == len(df):
            print(f"PASS: Row count matches the AWS dataset ({aws_rows:,})")
        else:
            print(f"WARN: Row count differs from AWS (Azure {len(df):,}, AWS {aws_rows:,})")
    else:
        print("SKIP: AWS row count comparison (no aws.parquet)")

    print("\n--- VALIDATION SUMMARY ---")
    print(f"Total records: {len(df):,}")
    print(f"Total columns: {len(df.columns)}")
    print(f"Date range: {dates.min():%Y-%m-%d} to {dates.max():%Y-%m-%d}")
    print(f"Total billing cost: ${cost.sum():,.2f}")
    print("All Azure validation checks passed!")


if __name__ == "__main__":
    validate_azure()