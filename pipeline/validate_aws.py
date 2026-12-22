
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from ingest import AWS_SCHEMA


DATA_DIR = Path(__file__).resolve().parent.parent / "data"

CSV_FILE = DATA_DIR / "test_aws.csv"
PARQUET_FILE = DATA_DIR / "ingested_aws.parquet"


def check(condition, message):
    if not condition:
        raise ValueError(f"FAILED: {message}")

    print(f"PASS: {message}")


def validate_aws():

    print("\n--- AWS DATASET VALIDATION ---\n")

    check(CSV_FILE.exists(), "CSV file exists")
    check(PARQUET_FILE.exists(), "Parquet file exists")

    csv_df = pd.read_csv(CSV_FILE, dtype=str)
    df = pd.read_parquet(PARQUET_FILE)

    schema = pq.read_schema(PARQUET_FILE)

    print(f"\nTotal records: {len(df):,}")
    print(f"Total columns: {len(df.columns)}\n")

    # Structure validation
    check(len(df) > 0, "Dataset is not empty")

    check(
        len(csv_df) == len(df),
        "CSV and Parquet row counts match"
    )

    check(
        list(csv_df.columns) == list(df.columns),
        "CSV and Parquet columns match"
    )

    check(
        schema.equals(AWS_SCHEMA, check_metadata=False),
        "AWS schema matches"
    )

    check(
        df.isna().sum().sum() == 0,
        "No missing values"
    )

    # Date validation
    check(
        (
            df["lineItem/UsageEndDate"]
            > df["lineItem/UsageStartDate"]
        ).all(),
        "Usage end dates are after start dates"
    )

    check(
        (
            df["bill/BillingPeriodStartDate"]
            == df["lineItem/UsageStartDate"]
            .dt.to_period("M").dt.to_timestamp()
        ).all(),
        "Billing periods are correct"
    )

    # Numerical validation
    numeric_columns = [
        "lineItem/UsageAmount",
        "lineItem/UnblendedRate",
        "lineItem/UnblendedCost",
        "lineItem/BlendedCost",
        "reservation/EffectiveCost"
    ]

    for column in numeric_columns:

        check(
            np.isfinite(df[column]).all(),
            f"{column} contains finite values"
        )

        check(
            (df[column] >= 0).all(),
            f"{column} contains no negative values"
        )

    # CSV and Parquet value consistency
    for column in AWS_SCHEMA.names:

        if column in numeric_columns:

            matches = np.allclose(
                pd.to_numeric(csv_df[column]),
                df[column],
                rtol=1e-12,
                atol=0
            )

        elif column in [
            "bill/BillingPeriodStartDate",
            "lineItem/UsageStartDate",
            "lineItem/UsageEndDate"
        ]:

            matches = (
                pd.to_datetime(csv_df[column])
                == df[column]
            ).all()

        else:

            matches = (
                csv_df[column].astype(str)
                == df[column].astype(str)
            ).all()

        check(matches, f"Data consistency: {column}")

    # Billing validation
    check(
        df["lineItem/CurrencyCode"].eq("USD").all(),
        "Currency is USD"
    )

    check(
        df["business_unit"].isin(
            ["Platform", "Product", "Data"]
        ).all(),
        "Business units are valid"
    )

    check(
        df["lineItem/LineItemType"].isin(
            ["Usage", "DiscountedUsage"]
        ).all(),
        "Line item types are valid"
    )

    usage = df[
        df["lineItem/LineItemType"] == "Usage"
    ]

    check(
        np.allclose(
            usage["lineItem/UsageAmount"]
            * usage["lineItem/UnblendedRate"],
            usage["lineItem/UnblendedCost"]
        ),
        "Usage cost calculations are correct"
    )

    print("\n--- VALIDATION SUMMARY ---")
    print(f"Total records: {len(df):,}")
    print(f"Total columns: {len(df.columns)}")
    print("All AWS validation checks passed!")


if __name__ == "__main__":
    validate_aws()
