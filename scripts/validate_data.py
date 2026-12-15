
import pandas as pd
from pathlib import Path

# Automatically identify the project folder
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "processed"


def validate_dataframe(df):
    """Validate a DataFrame and return its results."""

    return {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "is_empty": df.empty,
        "missing_values": df.isnull().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
        "column_types": df.dtypes.astype(str).to_dict()
    }


def validate_dataset(file_path):

    print("\n" + "=" * 50)
    print(f"VALIDATING: {file_path.name}")
    print("=" * 50)

    if not file_path.exists():
        print("STATUS: Dataset not available yet.")
        return {"status": "missing"}

    try:
        df = pd.read_parquet(file_path)
        results = validate_dataframe(df)

        print("\nTotal Rows:", results["total_rows"])

        if results["is_empty"]:
            print("WARNING: Dataset is empty.")
        else:
            print("\nMissing Values:", results["missing_values"])
            print("Duplicate Rows:", results["duplicate_rows"])
            print("Column Data Types:", results["column_types"])
            print("Total Columns:", results["total_columns"])

        print("\nValidation completed.")
        return {"status": "success", **results}

    except Exception as error:
        print("VALIDATION ERROR:", error)
        return {"status": "error", "message": str(error)}


if __name__ == "__main__":

    print("FINOPSFLOW DATA VALIDATION SYSTEM")

    aws_file = DATA_DIR / "aws_billing.parquet"
    azure_file = DATA_DIR / "azure_billing.parquet"

    validate_dataset(aws_file)
    validate_dataset(azure_file)
