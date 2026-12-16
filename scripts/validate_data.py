
import pandas as pd
from pathlib import Path

# Automatically identify the project folder
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "processed"


def validate_dataframe(df):
    """Validate a DataFrame and return its results."""

    cost_columns = [
        col for col in df.columns
        if "cost" in str(col).lower()
        and pd.api.types.is_numeric_dtype(df[col])
    ]

    negative_cost_rows = (
        int((df[cost_columns] < 0).any(axis=1).sum())
        if cost_columns else 0
    )

    return {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "is_empty": df.empty,
        "missing_values": df.isnull().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
        "negative_cost_rows": negative_cost_rows,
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
        print("Total Columns:", results["total_columns"])

        if results["is_empty"]:
            print("WARNING: Dataset is empty.")

        print("\nMissing Values:", results["missing_values"])
        print("Duplicate Rows:", results["duplicate_rows"])
        print("Negative Cost Rows:", results["negative_cost_rows"])
        print("Column Data Types:", results["column_types"])

        if results["negative_cost_rows"] > 0:
            print("WARNING: Negative costs detected. Review credits/refunds.")

        print("\nValidation completed.")
        return {"status": "success", **results}

    except Exception as error:
        print("VALIDATION ERROR:", error)
        return {"status": "error", "message": str(error)}


if __name__ == "__main__":

    print("FINOPSFLOW DATA VALIDATION SYSTEM")

    aws_file = DATA_DIR / "aws_billing.parquet"
    azure_file = DATA_DIR / "azure_billing.parquet"

    aws_result = validate_dataset(aws_file)
    azure_result = validate_dataset(azure_file)

    print("\n" + "=" * 50)
    print("FINAL VALIDATION SUMMARY")
    print("=" * 50)

    print("AWS Dataset:", aws_result["status"].upper())
    print("Azure Dataset:", azure_result["status"].upper())
