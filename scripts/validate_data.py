
import pandas as pd
from pathlib import Path


# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "processed"

# Required billing columns
REQUIRED_COLUMNS = ["account_id", "cost"]


def validate_dataframe(df):
    """Validate billing data and calculate data quality metrics."""

    total_rows = int(len(df))
    total_columns = int(len(df.columns))
    is_empty = bool(df.empty)

    # Missing values
    missing_values = df.isnull().sum().to_dict()
    total_missing_values = int(df.isnull().sum().sum())

    total_cells = total_rows * total_columns

    missing_percentage = (
        round((total_missing_values / total_cells) * 100, 2)
        if total_cells > 0 else 0.0
    )

    # Duplicate records
    duplicate_rows = int(df.duplicated().sum())

    duplicate_percentage = (
        round((duplicate_rows / total_rows) * 100, 2)
        if total_rows > 0 else 0.0
    )

    # Required column validation
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    is_schema_valid = len(missing_columns) == 0

    # Detect missing billing cost records
    missing_cost_rows = 0

    if "cost" in df.columns:
        missing_cost_rows = int(df["cost"].isna().sum())

    # Detect missing or blank account IDs
    missing_account_id_rows = 0

    if "account_id" in df.columns:
        missing_account_id_rows = int(
            (
                df["account_id"].isna()
                | df["account_id"].astype(str).str.strip().eq("")
            ).sum()
        )

    # Detect duplicate account IDs
    duplicate_account_id_rows = 0

    if "account_id" in df.columns:
        valid_account_ids = (
            df["account_id"]
            .dropna()
            .astype(str)
            .str.strip()
        )

        valid_account_ids = valid_account_ids[
            valid_account_ids != ""
        ]

        duplicate_account_id_rows = int(
            valid_account_ids.duplicated().sum()
        )

    # Convert cost values to numeric
    numeric_cost = pd.to_numeric(
        df["cost"], errors="coerce"
    ) if "cost" in df.columns else pd.Series(dtype="float64")

    # Detect negative cost values
    negative_cost_rows = int((numeric_cost < 0).sum())

    # Detect invalid cost values
    invalid_cost_rows = 0

    if "cost" in df.columns:
        invalid_cost_rows = int(
            (
                df["cost"].notna()
                & numeric_cost.isna()
            ).sum()
        )

    # Detect zero cost values
    zero_cost_rows = int((numeric_cost == 0).sum())

    # Calculate data quality score
    quality_score = round(
        100 - (missing_percentage * 0.5)
        - (duplicate_percentage * 0.5),
        2
    )

    quality_score = max(0.0, quality_score)

    # Column data types
    column_types = {
        column: str(dtype)
        for column, dtype in df.dtypes.items()
    }

    return {
        "total_rows": total_rows,
        "rows": total_rows,

        "total_columns": total_columns,
        "columns": total_columns,

        "is_empty": is_empty,
        "empty": is_empty,

        "missing_values": missing_values,
        "total_missing_values": total_missing_values,
        "missing_percentage": missing_percentage,

        "duplicate_rows": duplicate_rows,
        "duplicate_percentage": duplicate_percentage,

        "missing_columns": missing_columns,
        "missing_required_columns": missing_columns,

        "is_schema_valid": is_schema_valid,
        "schema_valid": is_schema_valid,

        "missing_cost_rows": missing_cost_rows,
        "missing_account_id_rows": missing_account_id_rows,
        "duplicate_account_id_rows": duplicate_account_id_rows,

        "negative_cost_rows": negative_cost_rows,
        "invalid_cost_rows": invalid_cost_rows,
        "zero_cost_rows": zero_cost_rows,

        "quality_score": quality_score,
        "column_types": column_types
    }


def validate_dataset(file_path, dataset_name="Dataset"):
    """Load and validate a Parquet billing dataset."""

    file_path = Path(file_path)

    if not file_path.exists():
        print(f"\n{dataset_name}: Dataset not available yet.")

        return {
            "status": "missing",
            "dataset": dataset_name,
            "file": str(file_path)
        }

    try:
        df = pd.read_parquet(file_path)
        result = validate_dataframe(df)

        print(f"\n{'=' * 45}")
        print(f"{dataset_name} Validation Report")
        print(f"{'=' * 45}")

        print("\nTotal rows:")
        print(result["total_rows"])

        print("\nTotal columns:")
        print(result["total_columns"])

        print("\nMissing values:")
        print(result["total_missing_values"])

        print("\nDuplicate rows:")
        print(result["duplicate_rows"])

        print("\nMissing required columns:")
        print(result["missing_columns"])

        print("\nMissing cost rows:")
        print(result["missing_cost_rows"])

        print("\nMissing account ID rows:")
        print(result["missing_account_id_rows"])

        print("\nDuplicate account ID rows:")
        print(result["duplicate_account_id_rows"])

        print("\nNegative cost rows:")
        print(result["negative_cost_rows"])

        print("\nInvalid cost rows:")
        print(result["invalid_cost_rows"])

        print("\nZero cost rows:")
        print(result["zero_cost_rows"])

        print("\nData quality score:")
        print(f"{result['quality_score']}%")

        print(f"\n{'=' * 45}")

        result["status"] = "success"
        result["dataset"] = dataset_name

        return result

    except Exception as error:
        print(f"\nError validating {dataset_name}: {error}")

        return {
            "status": "error",
            "dataset": dataset_name,
            "error": str(error)
        }


if __name__ == "__main__":

    aws_file = DATA_DIR / "aws_billing.parquet"
    azure_file = DATA_DIR / "azure_billing.parquet"

    aws_result = validate_dataset(
        aws_file,
        "AWS Billing Data"
    )

    azure_result = validate_dataset(
        azure_file,
        "Azure Billing Data"
    )
