
import pandas as pd
from pathlib import Path

# Automatically identify the main project folder
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "processed"


def validate_dataset(file_path):

    print("\n" + "=" * 50)
    print(f"VALIDATING: {file_path.name}")
    print("=" * 50)

    # Check whether the dataset exists
    if not file_path.exists():
        print("STATUS: Dataset not available yet.")
        return

    try:
        # Read Parquet dataset
        df = pd.read_parquet(file_path)

        # 1. Row count validation
        print("\n1. Total Rows:", len(df))

        if df.empty:
            print("WARNING: Dataset is empty.")
            return

        # 2. Missing value validation
        print("\n2. Missing Values:")

        missing_values = df.isnull().sum()
        missing_columns = missing_values[missing_values > 0]

        if missing_columns.empty:
            print("No missing values found.")
        else:
            print(missing_columns)

        # 3. Duplicate row validation
        print("\n3. Duplicate Rows:")

        duplicate_count = df.duplicated().sum()
        print("Duplicate rows:", duplicate_count)

        # 4. Column data type validation
        print("\n4. Column Data Types:")
        print(df.dtypes)

        # 5. Dataset summary
        print("\n5. Dataset Summary:")
        print("Total Columns:", len(df.columns))
        print("Total Rows:", len(df))

        print("\nValidation inspection completed.")

    except Exception as error:
        print("VALIDATION ERROR:", error)


if __name__ == "__main__":

    print("FINOPSFLOW DATA VALIDATION SYSTEM")

    aws_file = DATA_DIR / "aws_billing.parquet"
    azure_file = DATA_DIR / "azure_billing.parquet"

    validate_dataset(aws_file)
    validate_dataset(azure_file)
