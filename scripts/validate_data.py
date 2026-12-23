from pathlib import Path

import duckdb
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
AWS_RAW_DIR = PROJECT_ROOT / "data" / "raw" / "aws"
AWS_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "aws"
AZURE_RAW_DIR = PROJECT_ROOT / "data" / "raw" / "azure"
AZURE_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "azure"
DB_FILE = PROJECT_ROOT / "db" / "finopsflow.duckdb"


def check(condition, message):
    if not condition:
        raise AssertionError(f"FAILED: {message}")
    print(f"PASS: {message}")


def validate_parquet_csv(csv_path, parquet_path, numeric_columns):
    csv_df = pd.read_csv(csv_path)
    parquet_df = pd.read_parquet(parquet_path)
    check(len(csv_df) == len(parquet_df),
          f"{csv_path.name} and {parquet_path.name} row counts match")
    for column in numeric_columns:
        check(pd.to_numeric(csv_df[column], errors="raise").notna().all(),
              f"{column} is numeric in CSV")
        check(pd.to_numeric(parquet_df[column], errors="raise").notna().all(),
              f"{column} is numeric in Parquet")
    return len(csv_df), len(parquet_df)


def main():
    aws_csv = AWS_RAW_DIR / "aws.csv"
    aws_parquet = AWS_PROCESSED_DIR / "aws.parquet"
    azure_csv = AZURE_RAW_DIR / "azure.csv"
    azure_parquet = AZURE_PROCESSED_DIR / "azure.parquet"

    check(aws_csv.exists(), f"AWS source CSV exists ({aws_csv.name})")
    check(aws_parquet.exists(), f"AWS Parquet exists ({aws_parquet.name})")
    check(azure_csv.exists(), "Azure source CSV exists")
    check(azure_parquet.exists(), "Azure Parquet exists")

    validate_parquet_csv(
        aws_csv,
        aws_parquet,
        ["lineItem/UsageAmount", "lineItem/UnblendedRate",
         "lineItem/UnblendedCost", "lineItem/BlendedCost",
         "reservation/EffectiveCost"],
    )

    validate_parquet_csv(
        azure_csv,
        azure_parquet,
        ["Quantity", "UnitPrice", "PreTaxCost"],
    )

    aws_df = pd.read_parquet(aws_parquet)
    azure_df = pd.read_parquet(azure_parquet)

    check(aws_df.isna().sum().sum() == 0, "AWS critical data has no missing values")
    check(azure_df.isna().sum().sum() == 0, "Azure data has no missing values")
    check((aws_df["lineItem/UsageEndDate"] > aws_df["lineItem/UsageStartDate"]).all(),
          "AWS usage end timestamps follow start timestamps")
    check(pd.to_datetime(azure_df["BillingDate"], errors="raise").notna().all(),
          "Azure billing dates parse correctly")

    con = duckdb.connect(str(DB_FILE))
    con.execute(
        "CREATE OR REPLACE VIEW aws_billing AS "
        f"SELECT * FROM read_parquet('{aws_parquet.as_posix()}')"
    )
    con.execute(
        "CREATE OR REPLACE VIEW azure_billing AS "
        f"SELECT * FROM read_parquet('{azure_parquet.as_posix()}')"
    )

    aws_db_count = con.execute("SELECT COUNT(*) FROM aws_billing").fetchone()[0]
    azure_db_count = con.execute("SELECT COUNT(*) FROM azure_billing").fetchone()[0]
    check(aws_db_count == len(aws_df), "AWS DuckDB view row count matches Parquet")
    check(azure_db_count == len(azure_df), "Azure DuckDB view row count matches Parquet")

    aws_total = float(con.execute(
        'SELECT SUM("lineItem/UnblendedCost") FROM aws_billing'
    ).fetchone()[0])
    azure_total = float(con.execute(
        "SELECT SUM(PreTaxCost) FROM azure_billing"
    ).fetchone()[0])
    check(abs(aws_total - float(aws_df["lineItem/UnblendedCost"].sum())) < 0.01,
          "AWS cost total matches Parquet")
    check(abs(azure_total - float(azure_df["PreTaxCost"].sum())) < 0.01,
          "Azure cost total matches Parquet")
    con.close()

    print("\nValidation summary")
    print(f"AWS rows: {len(aws_df):,}; total UnblendedCost: ${aws_total:,.2f}")
    print(f"Azure rows: {len(azure_df):,}; total PreTaxCost: ${azure_total:,.2f}")


if __name__ == "__main__":
    main()
