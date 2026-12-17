import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def csv_to_parquet(input_file, output_file):

    # Read CSV file
    df = pd.read_csv(input_file)

    print("Input rows:", len(df))

    # Remove completely empty rows
    df = df.dropna(how="all")

    # Clean column names
    df.columns = df.columns.str.strip()

    # Convert to Parquet
    df.to_parquet(
        output_file,
        engine="pyarrow",
        index=False
    )

    # Read generated Parquet file
    result = pd.read_parquet(output_file)

    # Validate row count
    assert len(df) == len(result), "Row count mismatch!"

    print("Output rows:", len(result))
    print("Conversion successful!")
    print("Row count validation passed!")


if __name__ == "__main__":
    csv_to_parquet(
        DATA_DIR / "test_azure.csv",
        DATA_DIR / "test_azure.parquet"
    )