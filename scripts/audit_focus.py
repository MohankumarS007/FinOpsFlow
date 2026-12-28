
import argparse
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
FOCUS_DIR = PROJECT_ROOT / "data/processed/focus"

EXPECTED_SCHEMA = [
    ("CloudProvider", "VARCHAR"),
    ("BillingAccountId", "VARCHAR"),
    ("SubAccountId", "VARCHAR"),
    ("BillingPeriodStart", "TIMESTAMP"),
    ("BillingPeriodEnd", "TIMESTAMP"),
    ("ChargePeriodStart", "TIMESTAMP"),
    ("ChargePeriodEnd", "TIMESTAMP"),
    ("ChargeCategory", "VARCHAR"),
    ("ChargeDescription", "VARCHAR"),
    ("ServiceName", "VARCHAR"),
    ("ServiceCategory", "VARCHAR"),
    ("ResourceId", "VARCHAR"),
    ("Region", "VARCHAR"),
    ("ConsumedQuantity", "DOUBLE"),
    ("ConsumedUnit", "VARCHAR"),
    ("EffectiveCost", "DECIMAL(18,6)"),
    ("BilledCost", "DECIMAL(18,6)"),
    ("BillingCurrency", "VARCHAR"),
    ("business_unit", "VARCHAR"),
]


def audit(aws_path, azure_path):
    aws_path = Path(aws_path)
    azure_path = Path(azure_path)

    for path in (aws_path, azure_path):
        if not path.is_file():
            raise FileNotFoundError(path)

    con = duckdb.connect()

    try:
        aws = con.read_parquet(str(aws_path))
        azure = con.read_parquet(str(azure_path))

        aws.create_view("aws_focus")
        azure.create_view("azure_focus")

        aws_schema = list(zip(
            aws.columns,
            map(str, aws.types)
        ))

        azure_schema = list(zip(
            azure.columns,
            map(str, azure.types)
        ))

        print("\nCROSS-CLOUD FOCUS AUDIT")
        print("=" * 100)

        print("\n1. SIDE-BY-SIDE SCHEMA COMPARISON\n")

        print(
            f"{'AWS Column':<24}"
            f"{'AWS Type':<20}"
            f"{'Azure Column':<24}"
            f"{'Azure Type':<20}"
            f"Status"
        )

        print("-" * 100)

        for i in range(max(
            len(aws_schema), len(azure_schema)
        )):
            a = (
                aws_schema[i]
                if i < len(aws_schema)
                else ("Missing", "-")
            )

            b = (
                azure_schema[i]
                if i < len(azure_schema)
                else ("Missing", "-")
            )

            status = "PASS" if a == b else "FAIL"

            print(
                f"{a[0]:<24}{a[1]:<20}"
                f"{b[0]:<24}{b[1]:<20}{status}"
            )

        checks = {
            "AWS schema matches expected schema":
                aws_schema == EXPECTED_SCHEMA,

            "Azure schema matches expected schema":
                azure_schema == EXPECTED_SCHEMA,

            "AWS and Azure schemas match":
                aws_schema == azure_schema,
        }

        if not all(checks.values()):
            for name, passed in checks.items():
                print(f"{name}: {'PASS' if passed else 'FAIL'}")

            print("\nFINAL RESULT: FAIL")
            return False

        print("\n2. SAMPLE AWS EC2 RECORD\n")

        ec2 = con.sql("""
            SELECT *
            FROM aws_focus
            WHERE ServiceName = 'AmazonEC2'
            LIMIT 1
        """)

        ec2_rows = ec2.fetchall()
        print(ec2_rows)

        print("\n3. SAMPLE AZURE VIRTUAL MACHINE RECORD\n")

        vm = con.sql("""
            SELECT *
            FROM azure_focus
            WHERE ServiceName = 'Virtual Machines'
            LIMIT 1
        """)

        vm_rows = vm.fetchall()
        print(vm_rows)

        checks["AWS EC2 sample exists"] = bool(ec2_rows)
        checks["Azure VM sample exists"] = bool(vm_rows)

        print("\n4. ROW COUNTS AND COST TOTALS\n")

        summary = con.sql("""
            SELECT
                'AWS' AS Provider,
                COUNT(*) AS TotalRows,
                SUM(BilledCost) AS TotalBilledCost,
                SUM(EffectiveCost) AS TotalEffectiveCost
            FROM aws_focus

            UNION ALL

            SELECT
                'Azure',
                COUNT(*),
                SUM(BilledCost),
                SUM(EffectiveCost)
            FROM azure_focus
            ORDER BY Provider
        """)

        summary_rows = summary.fetchall()
        for row in summary_rows:
            print(row)

        totals = {
            provider: total_rows
            for provider, total_rows, _, _ in summary_rows
        }

        checks["AWS dataset is non-empty"] = totals.get("AWS", 0) > 0
        checks["Azure dataset is non-empty"] = totals.get("Azure", 0) > 0

        print("\n5. SERVICE CATEGORY DISTRIBUTION\n")

        for row in con.sql("""
            SELECT
                CloudProvider,
                ServiceCategory,
                COUNT(*) AS TotalRows,
                SUM(EffectiveCost) AS TotalCost
            FROM (
                SELECT * FROM aws_focus
                UNION ALL
                SELECT * FROM azure_focus
            ) AS combined
            GROUP BY CloudProvider, ServiceCategory
            ORDER BY CloudProvider, ServiceCategory
        """).fetchall():
            print(row)

        print("\n6. DATA QUALITY VALIDATION\n")

        for table, provider in [
            ("aws_focus", "AWS"),
            ("azure_focus", "Azure"),
        ]:
            invalid_rows = con.execute(f"""
                SELECT COUNT(*)
                FROM {table}
                WHERE
                    CloudProvider IS NULL
                    OR CloudProvider <> ?
                    OR BillingAccountId IS NULL
                    OR TRIM(BillingAccountId) = ''
                    OR SubAccountId IS NULL
                    OR TRIM(SubAccountId) = ''
                    OR ResourceId IS NULL
                    OR TRIM(ResourceId) = ''
                    OR BillingCurrency IS NULL
                    OR TRIM(BillingCurrency) = ''
                    OR ServiceName IS NULL
                    OR TRIM(ServiceName) = ''
                    OR ServiceCategory IS NULL
                    OR ServiceCategory NOT IN (
                        'Compute',
                        'Database',
                        'Storage',
                        'Networking'
                    )
                    OR EffectiveCost IS NULL
                    OR EffectiveCost < 0
                    OR BilledCost IS NULL
                    OR BilledCost < 0
                    OR ConsumedQuantity IS NULL
                    OR NOT ISFINITE(ConsumedQuantity)
                    OR ConsumedQuantity < 0
                    OR BillingPeriodStart IS NULL
                    OR BillingPeriodEnd IS NULL
                    OR BillingPeriodEnd < BillingPeriodStart
                    OR ChargePeriodStart IS NULL
                    OR ChargePeriodEnd IS NULL
                    OR ChargePeriodEnd < ChargePeriodStart
            """, [provider]).fetchall()[0][0]

            print(f"{provider} invalid rows: {invalid_rows:,}")

            checks[f"{provider} data quality"] = (
                invalid_rows == 0
            )

        azure_cost_mismatches = con.sql("""
            SELECT COUNT(*)
            FROM azure_focus
            WHERE BilledCost IS DISTINCT FROM EffectiveCost
        """).fetchall()[0][0]

        checks["Azure BilledCost equals EffectiveCost"] = (
            azure_cost_mismatches == 0
        )

        print("\n7. FINAL VALIDATION SUMMARY\n")

        for name, passed in checks.items():
            print(f"{name}: {'PASS' if passed else 'FAIL'}")

        passed_count = sum(checks.values())

        print(
            f"\nChecks passed: "
            f"{passed_count}/{len(checks)}"
        )

        success = all(checks.values())

        print(f"FINAL RESULT: {'PASS' if success else 'FAIL'}")

        return success

    finally:
        con.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Audit AWS and Azure FOCUS datasets"
    )

    parser.add_argument(
        "--aws",
        type=Path,
        default=FOCUS_DIR / "aws_focus.parquet"
    )

    parser.add_argument(
        "--azure",
        type=Path,
        default=FOCUS_DIR / "azure_focus.parquet"
    )

    args = parser.parse_args()

    raise SystemExit(
        0 if audit(args.aws, args.azure) else 1
    )
