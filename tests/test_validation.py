import csv
import tempfile
import unittest
from pathlib import Path

import pyarrow.parquet as pq

from scripts.ingest import AZURE_SCHEMA, csv_to_parquet


class IngestionValidationTests(unittest.TestCase):
    def test_ingestion_preserves_schema_and_rows(self):
        row = {
            "SubscriptionId": "sub-test",
            "BillingDate": "2026-01-01",
            "ServiceName": "Virtual Machines",
            "MeterCategory": "Compute",
            "ResourceId": "azure-resource-test",
            "ResourceLocation": "eastus",
            "Quantity": "10",
            "UnitOfMeasure": "Hours",
            "UnitPrice": "0.100000",
            "PreTaxCost": "1.000000",
            "Currency": "USD",
            "business_unit": "Platform",
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "azure.csv"
            output_path = Path(temp_dir) / "azure.parquet"
            with input_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=AZURE_SCHEMA.names)
                writer.writeheader()
                writer.writerow(row)

            csv_to_parquet(input_path, output_path, AZURE_SCHEMA)

            table = pq.read_table(output_path)
            self.assertEqual(table.num_rows, 1)
            self.assertTrue(
                table.schema.equals(AZURE_SCHEMA, check_metadata=False)
            )

    def test_ingestion_rejects_missing_schema_columns(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "invalid.csv"
            output_path = Path(temp_dir) / "invalid.parquet"
            input_path.write_text("SubscriptionId\nsub-test\n", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "Schema mismatch"):
                csv_to_parquet(input_path, output_path, AZURE_SCHEMA)


if __name__ == "__main__":
    unittest.main()
