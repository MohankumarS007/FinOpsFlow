
import pandas as pd
from pathlib import Path

# Project directory and processed data folder
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "processed"

# Required billing columns
REQUIRED_COLUMNS = ["account_id", "cost"]


def validate_dataframe(df):
    """Validate billing data and return data quality metrics."""

    total_rows = len(df)
    total_columns = len(df.columns)

    # Check whether dataset is empty
    is_empty = df.empty

    # Check required columns
    missing_required_columns = [
        col for col in REQUIRED_COLUMNS if col not in df.columns
    ]

    schema_valid = len(missing_required_columns) == 0

    # Missing value analysis
    missing_values = df.isnull().sum().to_dict()
    total_missing_values = int(df.isnull().sum().sum())

    total_cells = total_rows * total_columns

    if total_cells > 0:
        missing_percentage = (
            total_missing_values / total_cells
        ) * 100
    else:
        missing_percentage = 0.0

    # Duplicate row analysis
    duplicate_rows = int(df.duplicated().sum())

    if total_rows > 0:
        duplicate_percentage = (
            duplicate_rows / total_rows
        ) * 100
    else:
        duplicate_percentage = 0.0

    # Identify columns containing cost information
    cost_columns = [
        col for col in df.columns
        if "cost" in str(col).lower()
    ]

    # Detect negative cost records
    if cost_columns and total_rows > 0:
        numeric_costs = df[cost_columns].apply(
            pd.to_numeric, errors="coerce"
        )

        negative_cost_rows = int(
            (numeric_costs < 0).any(axis=1).sum()
        )
    else:
        negative_cost_rows = 0

    # Detect invalid cost values
    invalid_cost_rows = 0

    if "cost" in df.columns:
        numeric_cost = pd.to_numeric(
            df["cost"], errors="coerce"
        )

        invalid_cost_rows = int(
            (df["cost"].notna() & numeric_cost.isna()).sum()
        )

    # Detect missing billing cost records
    missing_cost_rows = 0

    if "cost" in df.columns:
        missing_cost_rows = int(df["cost"].isna().sum())

    # Detect zero-cost billing records
    zero_cost_rows = 0

    if "cost" in df.columns and total_rows > 0:
        numeric_cost = pd.to_numeric(
            df["cost"], errors="coerce"
        )

        zero_cost_rows = int(
            (numeric_cost == 0).sum()
        )

    # Calculate data quality score
    quality_score = round(
        100 - (
            (missing_percentage + duplicate_percentage) / 2
        ),
        2
    )

    # Column data types
    column_types = {
        col: str(dtype)
        for col, dtype in df.dtypes.items()
    }

    return {
        "rows": total_rows,
        "total_rows": total_rows,
        "columns": total_columns,
        "total_columns": total_columns,
        "empty": is_empty,
        "is_empty": is_empty,
        "schema_valid": schema_valid,
        "is_schema_valid": schema_valid,
        "missing_required_columns": missing_required_columns,
        "missing_columns": missing_required_columns,
        "missing_values": missing_values,
        "total_missing_values": total_missing_values,
        "missing_percentage": round(missing_percentage, 2),
        "duplicate_rows": duplicate_rows,
        "duplicate_percentage": round(duplicate_percentage, 2),
        "negative_cost_rows": negative_cost_rows,
        "invalid_cost_rows": invalid_cost_rows,
        "missing_cost_rows": missing_cost_rows,
        "zero_cost_rows": zero_cost_rows,
        "quality_score": quality_score,
        "column_types": column_types
    }


def validate_dataset(file_path):
    """Load and validate a Parquet billing dataset."""

    file_path = Path(file_path)

    print("\n" + "=" * 50)
    print(f"Validating: {file_path.name}")
    print("=" * 50)

    if not file_path.exists():
        print("Dataset not available yet.")
        return {"status": "missing"}

    try:
        df = pd.read_parquet(file_path)
        result = validate_dataframe(df)

        print("Total rows:", result["total_rows"])
        print("Total columns:", result["columns"])

        print("\nMissing values:")
        print(result["missing_values"])

        print("\nDuplicate rows:")
        print(result["duplicate_rows"])

        print("\nSchema valid:")
        print(result["schema_valid"])

        print("\nNegative cost rows:")
        print(result["negative_cost_rows"])

        print("\nInvalid cost rows:")
        print(result["invalid_cost_rows"])

        print("\nMissing cost rows:")
        print(result["missing_cost_rows"])

        print("\nZero cost rows:")
        print(result["zero_cost_rows"])

        print("\nData Quality Score:")
        print(result["quality_score"], "%")

        result["status"] = "success"
        return result

    except Exception as error:
        print("Validation error:", error)
        return {
            "status": "error",
            "error": str(error)
        }


def main():
    """Validate AWS and Azure billing datasets."""

    datasets = [
        "aws_billing.parquet",
        "azure_billing.parquet"
    ]

    for dataset in datasets:
        file_path = DATA_DIR / dataset
        validate_dataset(file_path)


if __name__ == "__main__":
    main()
