
import argparse
from decimal import Decimal
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


PROJECT_ROOT = Path(__file__).resolve().parent.parent
AWS_CSV = PROJECT_ROOT / "data" / "raw" / "aws" / "aws.csv"
AWS_PARQUET = PROJECT_ROOT / "data" / "processed" / "aws" / "aws.parquet"
AZURE_CSV = PROJECT_ROOT / "data" / "raw" / "azure" / "azure.csv"
AZURE_PARQUET = PROJECT_ROOT / "data" / "processed" / "azure" / "azure.parquet"


# =========================
# AZURE BILLING SCHEMA
# =========================

AZURE_SCHEMA = pa.schema([
    ("SubscriptionId", pa.string()),
    ("BillingDate", pa.date32()),
    ("ServiceName", pa.string()),
    ("MeterCategory", pa.string()),
    ("ResourceId", pa.string()),
    ("ResourceLocation", pa.string()),
    ("Quantity", pa.float64()),
    ("UnitOfMeasure", pa.string()),
    ("UnitPrice", pa.decimal128(18, 6)),
    ("PreTaxCost", pa.decimal128(18, 6)),
    ("Currency", pa.string()),
    ("business_unit", pa.string())
])


# =========================
# AWS BILLING SCHEMA
# =========================

AWS_SCHEMA = pa.schema([
    ("bill/BillingPeriodStartDate", pa.timestamp("us")),
    ("lineItem/UsageStartDate", pa.timestamp("us")),
    ("lineItem/UsageEndDate", pa.timestamp("us")),
    ("bill/PayerAccountId", pa.large_string()),
    ("lineItem/UsageAccountId", pa.large_string()),
    ("lineItem/ProductCode", pa.large_string()),
    ("lineItem/UsageType", pa.large_string()),
    ("lineItem/ResourceId", pa.large_string()),
    ("product/region", pa.large_string()),
    ("lineItem/LineItemType", pa.large_string()),
    ("lineItem/UsageAmount", pa.float64()),
    ("pricing/unit", pa.large_string()),
    ("lineItem/UnblendedRate", pa.float64()),
    ("lineItem/UnblendedCost", pa.float64()),
    ("lineItem/BlendedCost", pa.float64()),
    ("reservation/EffectiveCost", pa.float64()),
    ("lineItem/CurrencyCode", pa.large_string()),
    ("business_unit", pa.large_string())
])


# =========================
# CSV TO PARQUET CONVERSION
# =========================

def csv_to_parquet(input_file, output_file, schema=None):

    input_file = Path(input_file)
    output_file = Path(output_file)

    if not input_file.exists():
        raise FileNotFoundError(
            f"Input file not found: {input_file}"
        )

    print(f"\nProcessing: {input_file.name}")

    df = pd.read_csv(
    input_file,
    dtype=str if schema is not None else None
)

    print("Input rows:", len(df))

    # Basic cleaning
    df = df.dropna(how="all")
    df.columns = df.columns.str.strip()

    if schema is not None:

        missing_columns = [
            name for name in schema.names
            if name not in df.columns
        ]

        extra_columns = [
            name for name in df.columns
            if name not in schema.names
        ]

        if missing_columns or extra_columns:
            raise ValueError(
                f"Schema mismatch! "
                f"Missing: {missing_columns}, "
                f"Unexpected: {extra_columns}"
            )

        df = df[schema.names]

        if df.isna().any().any():
            raise ValueError("Missing values detected!")

        # Convert columns according to schema
        for field in schema:

            column = field.name
            dtype = field.type

            if pa.types.is_date(dtype):

                df[column] = pd.to_datetime(
                    df[column],
                    errors="raise"
                ).dt.date

            elif pa.types.is_timestamp(dtype):

                df[column] = pd.to_datetime(
                    df[column],
                    errors="raise"
                )

            elif pa.types.is_floating(dtype):

                df[column] = pd.to_numeric(
                    df[column],
                    errors="raise"
                ).astype("float64")

            elif pa.types.is_decimal(dtype):

                df[column] = df[column].map(Decimal)

        table = pa.Table.from_pandas(
            df,
            schema=schema,
            preserve_index=False
        )

    else:

        table = pa.Table.from_pandas(
            df,
            preserve_index=False
        )

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    pq.write_table(table, output_file)

    # Validate generated Parquet
    result = pq.read_table(output_file)

    if len(df) != result.num_rows:
        raise ValueError("Row count mismatch!")

    if schema is not None:
        if not result.schema.equals(
            schema,
            check_metadata=False
        ):
            raise ValueError("Output schema mismatch!")

        if any(col.null_count for col in result.columns):
            raise ValueError("Output contains missing values!")

    print("Output rows:", result.num_rows)
    print("Output columns:", result.num_columns)
    print("Row count validation passed!")
    print("Schema validation passed!" if schema is not None
          else "Schema inferred.")
    print("Conversion successful!")
    print(f"Saved to: {output_file}")


def ingest_provider(provider):
    if provider in ["azure", "both"]:
        print("\n--- AZURE INGESTION ---")
        csv_to_parquet(AZURE_CSV, AZURE_PARQUET, schema=AZURE_SCHEMA)

    if provider in ["aws", "both"]:
        print("\n--- AWS INGESTION ---")
        csv_to_parquet(AWS_CSV, AWS_PARQUET, schema=AWS_SCHEMA)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="FinOpsFlow cloud billing ingestion"
    )

    parser.add_argument(
        "--provider",
        choices=["azure", "aws", "both"],
        default="azure"
    )

    args = parser.parse_args()
    ingest_provider(args.provider)
    print("\nIngestion pipeline completed successfully!")
