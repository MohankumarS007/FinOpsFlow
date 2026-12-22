
import pandas as pd
from pathlib import Path

# Identify the project folder
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "processed"

# Required billing columns
REQUIRED_COLUMNS = ["account_id", "cost"]


def validate_dataframe(df):
    """Validate billing data and calculate data quality metrics."""

    total_rows = len(df)
    total_columns = len(df.columns)
    total_cells = total_rows * total_columns

    # Check required columns
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    is_schema_valid = len(missing_columns) == 0

    # Validate numeric billing costs
    invalid_cost_rows = 0

    if "cost" in df.columns:
        numeric_cost = pd.to_numeric(df["cost"], errors="coerce")

        invalid_cost_rows = int(
            (df["cost"].notna() & numeric_cost.isna()).sum()
        )

    # Check missing values
    missing_values = df.isnull().sum().to_dict()
    total_missing = int(df.isnull().sum().sum())

    # Check duplicate rows
    duplicate_rows = int(df.duplicated().sum())

        # Identify cost columns, including mixed-type columns
    cost_columns = [
        col for col in df.columns
        if "cost" in str(col).lower()
    ]

       # Detect negative cost records, including mixed-type columns
    if cost_columns and total_rows > 0:
        numeric_costs = df[cost_columns].apply(
            pd.to_numeric, errors="coerce"
        )
        negative_cost_rows = int(
            (numeric_costs < 0).any(axis=1).sum()
        )
    else:
        negative_cost_rows = 0

    # Calculate data quality percentages
    missing_percentage = (
        (total_missing / total_cells) * 100
        if total_cells > 0 else 0
    )

    duplicate_percentage = (
        (duplicate_rows / total_rows) * 100
        if total_rows > 0 else 0
    )

    # Project-defined data quality score
    quality_score = round(
        100 - ((missing_percentage + duplicate_percentage) / 2),
        2
    )

    return {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "is_empty": df.empty,

        # Schema validation results
        "required_columns": REQUIRED_COLUMNS,
        "missing_columns": missing_columns,
        "is_schema_valid": is_schema_valid,

        # Missing value results
        "missing_values": missing_values,
        "total_missing": total_missing,
        "missing_percentage": round(missing_percentage, 2),

        # Duplicate results
        "duplicate_rows": duplicate_rows,
        "duplicate_percentage": round(duplicate_percentage, 2),

        # Cost validation
        "negative_cost_rows": negative_cost_rows,
        "invalid_cost_rows": invalid_cost_rows,

        # Quality score
        "quality_score": quality_score,

        # Column information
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

        # Display schema validation
        print("\nSCHEMA VALIDATION")
        print("-" * 30)
        print("Required Columns:", results["required_columns"])
        print("Missing Columns:", results["missing_columns"])
        print("Schema Valid:", results["is_schema_valid"])

        if not results["is_schema_valid"]:
            print("WARNING: Required columns are missing.")

        # Display missing values
        print("\nMissing Values:", results["missing_values"])
        print("Total Missing Values:", results["total_missing"])
        print("Missing Percentage:", results["missing_percentage"], "%")

        # Display duplicates
        print("\nDuplicate Rows:", results["duplicate_rows"])
        print("Duplicate Percentage:", results["duplicate_percentage"], "%")

        # Display cost validation
        print("\nNegative Cost Rows:", results["negative_cost_rows"])
        print("Invalid Cost Rows:", results["invalid_cost_rows"])

        if results["invalid_cost_rows"] > 0:
            print("WARNING: Non-numeric billing costs detected.")

        # Display quality report
        print("\nDATA QUALITY REPORT")
        print("-" * 30)
        print("Quality Score:", results["quality_score"], "/ 100")

        if results["quality_score"] >= 90:
            print("Quality Status: EXCELLENT")
        elif results["quality_score"] >= 70:
            print("Quality Status: GOOD")
        else:
            print("Quality Status: NEEDS IMPROVEMENT")

        if results["negative_cost_rows"] > 0:
            print("\nWARNING: Negative costs detected.")
            print("Review possible cloud credits or refunds.")

        print("\nColumn Data Types:", results["column_types"])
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
