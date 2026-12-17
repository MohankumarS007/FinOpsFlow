import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Define Azure billing schema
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


def csv_to_parquet(input_file, output_file, schema=None):

    if schema is not None:
        # Preserve original decimal values during CSV reading
        df = pd.read_csv(input_file, dtype=str)
    else:
        df = pd.read_csv(input_file)

    print("Input rows:", len(df))

    # Basic data cleaning
    df = df.dropna(how="all")
    df.columns = df.columns.str.strip()

    if schema is not None:

        from decimal import Decimal

        df["BillingDate"] = pd.to_datetime(
            df["BillingDate"], errors="raise"
        ).dt.date

        df["Quantity"] = pd.to_numeric(
            df["Quantity"], errors="raise"
        )

        for column in ["UnitPrice", "PreTaxCost"]:
            df[column] = df[column].map(Decimal)

        table = pa.Table.from_pandas(
            df,
            schema=schema,
            preserve_index=False
        )

        pq.write_table(table, output_file)

    else:
        df.to_parquet(
            output_file,
            engine="pyarrow",
            index=False
        )

    # Validate row count
    result = pd.read_parquet(output_file)

    assert len(df) == len(result), "Row count mismatch!"

    print("Output rows:", len(result))
    print("Conversion successful!")
    print("Row count validation passed!")


if __name__ == "__main__":
    csv_to_parquet(
        DATA_DIR / "azure.csv",
        DATA_DIR / "azure.parquet",
        schema=AZURE_SCHEMA
    )