
import argparse
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_INPUT = (
    PROJECT_ROOT / "data/processed/azure/azure.parquet"
)

DEFAULT_OUTPUT = (
    PROJECT_ROOT / "data/processed/focus/azure_focus.parquet"
)


def transform(input_path, output_path):
    input_path = Path(input_path).resolve()
    output_path = Path(output_path).resolve()

    if not input_path.is_file():
        raise FileNotFoundError(input_path)

    if input_path == output_path:
        raise ValueError("Input and output must be different files")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect()

    try:
        if input_path.suffix.lower() == ".parquet":
            source = con.read_parquet(str(input_path))
        elif input_path.suffix.lower() == ".csv":
            source = con.read_csv(str(input_path), all_varchar=True)
        else:
            raise ValueError("Input must be CSV or Parquet")

        source.create_view("azure_source")

        con.execute("""
            CREATE TEMP TABLE azure_focus AS
            SELECT
                CAST('Azure' AS VARCHAR) AS CloudProvider,
                CAST(SubscriptionId AS VARCHAR) AS BillingAccountId,
                CAST('Not Applicable' AS VARCHAR) AS SubAccountId,

                CAST(
                    DATE_TRUNC('month', CAST(BillingDate AS DATE))
                    AS TIMESTAMP
                ) AS BillingPeriodStart,

                CAST(
                    DATE_TRUNC('month', CAST(BillingDate AS DATE))
                    + INTERVAL '1 month'
                    - INTERVAL '1 microsecond'
                    AS TIMESTAMP
                ) AS BillingPeriodEnd,

                CAST(BillingDate AS TIMESTAMP)
                    AS ChargePeriodStart,

                CAST(
                    CAST(BillingDate AS DATE) + INTERVAL '1 day'
                    AS TIMESTAMP
                ) AS ChargePeriodEnd,

                CAST('Usage' AS VARCHAR) AS ChargeCategory,
                CAST(MeterCategory AS VARCHAR) AS ChargeDescription,
                CAST(ServiceName AS VARCHAR) AS ServiceName,

                CAST(
                    CASE
                        WHEN ServiceName IN (
                            'Virtual Machines', 'Azure Functions'
                        ) THEN 'Compute'

                        WHEN ServiceName = 'SQL Database'
                            THEN 'Database'

                        WHEN ServiceName = 'Blob Storage'
                            THEN 'Storage'

                        WHEN ServiceName IN (
                            'Virtual Network', 'Azure CDN'
                        ) THEN 'Networking'

                        ELSE 'Other'
                    END AS VARCHAR
                ) AS ServiceCategory,

                CAST(ResourceId AS VARCHAR) AS ResourceId,
                CAST(ResourceLocation AS VARCHAR) AS Region,
                CAST(Quantity AS DOUBLE) AS ConsumedQuantity,
                CAST(UnitOfMeasure AS VARCHAR) AS ConsumedUnit,
                CAST(PreTaxCost AS DECIMAL(18, 6)) AS EffectiveCost,
                CAST(PreTaxCost AS DECIMAL(18, 6)) AS BilledCost,
                CAST(Currency AS VARCHAR) AS BillingCurrency,
                CAST(business_unit AS VARCHAR) AS business_unit

            FROM azure_source
        """)

        source_rows, source_cost = con.execute("""
            SELECT
                COUNT(*),
                SUM(CAST(PreTaxCost AS DECIMAL(18, 6)))
            FROM azure_source
        """).fetchall()[0]

        output_rows, effective_cost, billed_cost = con.execute("""
            SELECT
                COUNT(*),
                SUM(EffectiveCost),
                SUM(BilledCost)
            FROM azure_focus
        """).fetchall()[0]

        invalid_rows = con.execute("""
            SELECT COUNT(*)
            FROM azure_focus
            WHERE
                BillingAccountId IS NULL
                OR TRIM(BillingAccountId) = ''
                OR ResourceId IS NULL
                OR TRIM(ResourceId) = ''
                OR BillingCurrency IS NULL
                OR TRIM(BillingCurrency) = ''
                OR ChargePeriodStart IS NULL
                OR ChargePeriodEnd IS NULL
                OR EffectiveCost IS NULL
                OR EffectiveCost < 0
                OR BilledCost IS NULL
                OR BilledCost < 0
                OR ConsumedQuantity IS NULL
                OR NOT ISFINITE(ConsumedQuantity)
                OR ConsumedQuantity < 0
                OR ServiceCategory IS NULL
                OR ServiceCategory NOT IN (
                    'Compute', 'Database', 'Storage', 'Networking'
                )
        """).fetchall()[0][0]

        checks = {
            "Non-empty dataset": source_rows > 0,
            "Row count matches": source_rows == output_rows,
            "EffectiveCost matches": source_cost == effective_cost,
            "BilledCost matches": source_cost == billed_cost,
            "No invalid records": invalid_rows == 0,
        }

        print("\nAZURE FOCUS VALIDATION")
        print("-" * 45)

        print(f"Source rows:       {source_rows:,}")
        print(f"Transformed rows:  {output_rows:,}")
        print(f"Invalid rows:      {invalid_rows:,}")
        print(f"Source cost:       {source_cost}")
        print(f"EffectiveCost:     {effective_cost}")
        print(f"BilledCost:        {billed_cost}")

        print("\nValidation checks:")

        for name, passed in checks.items():
            print(f"{name}: {'PASS' if passed else 'FAIL'}")

        if not all(checks.values()):
            raise ValueError("Azure FOCUS validation FAILED")

        con.table("azure_focus").write_parquet(str(output_path))

        saved_rows = con.read_parquet(
            str(output_path)
        ).aggregate("COUNT(*)").fetchall()[0][0]

        if saved_rows != source_rows:
            raise ValueError("Saved Parquet row count mismatch")

        print("\nService category distribution:")

        category_rows = con.sql("""
            SELECT
                ServiceCategory,
                COUNT(*) AS TotalRows,
                SUM(EffectiveCost) AS TotalCost
            FROM azure_focus
            GROUP BY ServiceCategory
            ORDER BY ServiceCategory
        """).fetchall()
        for row in category_rows:
            print(row)

        print(f"\nOutput: {output_path}")
        print("FINAL RESULT: PASS")

    finally:
        con.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Transform Azure billing data into FOCUS format"
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT
    )

    args = parser.parse_args()

    transform(args.input, args.output)
