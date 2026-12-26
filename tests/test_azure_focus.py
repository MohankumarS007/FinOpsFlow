
import csv
import unittest
import tempfile

from pathlib import Path
from decimal import Decimal
from datetime import datetime

import duckdb

from scripts.azure_focus_duckdb import transform
from scripts.audit_focus import audit, EXPECTED_SCHEMA


class AzureFocusTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.folder = Path(self.temp_dir.name)
        self.input_file = self.folder / "azure.csv"
        self.output_file = self.folder / "azure_focus.parquet"

        self.services = [
            ("Virtual Machines", "Compute"),
            ("Azure Functions", "Compute"),
            ("SQL Database", "Database"),
            ("Blob Storage", "Storage"),
            ("Virtual Network", "Networking"),
            ("Azure CDN", "Networking"),
        ]

        self.fields = [
            "SubscriptionId",
            "BillingDate",
            "ServiceName",
            "MeterCategory",
            "ResourceId",
            "ResourceLocation",
            "Quantity",
            "UnitOfMeasure",
            "PreTaxCost",
            "Currency",
            "business_unit",
        ]

        self.rows = []

        for i, (service, category) in enumerate(self.services):
            self.rows.append({
                "SubscriptionId": "sub-test",
                "BillingDate": "2026-06-15",
                "ServiceName": service,
                "MeterCategory": category,
                "ResourceId": f"resource-{i}",
                "ResourceLocation": "eastus",
                "Quantity": "10",
                "UnitOfMeasure": "Hours",
                "PreTaxCost": "1.234567",
                "Currency": "USD",
                "business_unit": "Platform",
            })

        self.write_source()

    def write_source(self):
        with self.input_file.open(
            "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file, fieldnames=self.fields
            )
            writer.writeheader()
            writer.writerows(self.rows)

    def run_transform(self):
        transform(self.input_file, self.output_file)

        return duckdb.read_parquet(
            str(self.output_file)
        )

    def test_row_count_preserved(self):
        result = self.run_transform()

        count = result.aggregate(
            "COUNT(*)"
        ).fetchall()[0][0]

        self.assertEqual(count, 6)

    def test_service_category_mapping(self):
        result = self.run_transform()

        actual = dict(
            result.project(
                "ServiceName, ServiceCategory"
            ).fetchall()
        )

        self.assertEqual(actual, dict(self.services))

    def test_cost_preservation(self):
        result = self.run_transform()

        effective, billed = result.aggregate(
            "SUM(EffectiveCost), SUM(BilledCost)"
        ).fetchall()[0]

        expected = Decimal("7.407402")

        self.assertEqual(effective, expected)
        self.assertEqual(billed, expected)

    def test_billing_and_charge_dates(self):
        result = self.run_transform()

        start, end, charge_start, charge_end = (
            result.project(
                "BillingPeriodStart, BillingPeriodEnd, "
                "ChargePeriodStart, ChargePeriodEnd"
            ).limit(1).fetchall()[0]
        )

        self.assertEqual(
            start, datetime(2026, 6, 1)
        )

        self.assertEqual(
            end,
            datetime(2026, 6, 30, 23, 59, 59, 999999)
        )

        self.assertEqual(
            charge_start, datetime(2026, 6, 15)
        )

        self.assertEqual(
            charge_end, datetime(2026, 6, 16)
        )

    def test_focus_schema(self):
        result = self.run_transform()

        actual = list(zip(
            result.columns,
            map(str, result.types)
        ))

        self.assertEqual(actual, EXPECTED_SCHEMA)

    def test_negative_cost_rejected(self):
        self.rows[0]["PreTaxCost"] = "-10"
        self.write_source()

        with self.assertRaises(ValueError):
            transform(
                self.input_file, self.output_file
            )

        self.assertFalse(self.output_file.exists())

    def test_unknown_service_rejected(self):
        self.rows[0]["ServiceName"] = "Unknown Service"
        self.write_source()

        with self.assertRaises(ValueError):
            transform(
                self.input_file, self.output_file
            )

    def test_empty_dataset_rejected(self):
        self.rows = []
        self.write_source()

        with self.assertRaises(ValueError):
            transform(
                self.input_file, self.output_file
            )

    def test_parquet_input(self):
        parquet_input = self.folder / "source.parquet"

        duckdb.read_csv(
            str(self.input_file),
            all_varchar=True
        ).write_parquet(str(parquet_input))

        transform(parquet_input, self.output_file)

        result = duckdb.read_parquet(
            str(self.output_file)
        )

        self.assertEqual(
            result.aggregate("COUNT(*)").fetchall()[0][0],
            6
        )

    def test_audit_detects_schema_mismatch(self):
        self.run_transform()

        invalid_aws = self.folder / "invalid_aws.parquet"

        duckdb.sql(
            "SELECT 'AWS' AS CloudProvider"
        ).write_parquet(str(invalid_aws))

        self.assertFalse(
            audit(invalid_aws, self.output_file)
        )


if __name__ == "__main__":
    unittest.main()
