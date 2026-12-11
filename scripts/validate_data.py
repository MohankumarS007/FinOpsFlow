
import pandas as pd
from pathlib import Path

# Project data folder
DATA_DIR = Path("data")

def validate_dataset(file_path):
    print(f"\nValidating: {file_path}")

    if not file_path.exists():
        print("Dataset not available yet.")
        return

    df = pd.read_parquet(file_path)

    print("Total rows:", len(df))
    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nColumn data types:")
    print(df.dtypes)

if __name__ == "__main__":
    print("FinOpsFlow Data Validation")
    print("Waiting for AWS and Azure Parquet datasets...")

    validate_dataset(DATA_DIR / "processed" / "aws_billing.parquet")
    validate_dataset(DATA_DIR / "processed" / "azure_billing.parquet")
