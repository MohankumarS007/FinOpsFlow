import pandas as pd
import numpy as np
import pyarrow.parquet as pq
from decimal import Decimal
from pathlib import Path
from ingest import AZURE_SCHEMA

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Read both datasets
csv_df = pd.read_csv(
    DATA_DIR / "azure.csv",
    dtype=str
)

parquet_df = pd.read_parquet(
    DATA_DIR / "azure.parquet"
)

print("Starting Azure data validation...\n")

# 1. Row count validation
assert len(csv_df) == len(parquet_df), "Row count mismatch!"
print("PASS: Row count validation")

# 2. Missing values validation
assert not parquet_df.isnull().any().any(), "Missing values found!"
print("PASS: No missing values")

# 3. Schema validation
actual_schema = pq.read_schema(DATA_DIR / "azure.parquet")

assert actual_schema.equals(
    AZURE_SCHEMA,
    check_metadata=False
), "Schema mismatch!"

print("PASS: Schema validation")

# 4. Numeric value validation
assert np.isfinite(parquet_df["Quantity"]).all()
assert (parquet_df["Quantity"] >= 0).all()
assert (parquet_df["UnitPrice"] >= 0).all()
assert (parquet_df["PreTaxCost"] >= 0).all()

print("PASS: Numeric value validation")

# 5. Resource ID validation
assert parquet_df["ResourceId"].str.strip().ne("").all()
print("PASS: Resource ID validation")

# 6. Exact cost preservation
csv_cost = sum(csv_df["PreTaxCost"].map(Decimal))
parquet_cost = sum(parquet_df["PreTaxCost"])

assert csv_cost == parquet_cost, "Total cost mismatch!"
print("PASS: Exact billing cost preserved")

# 7. Currency validation
assert (parquet_df["Currency"] == "USD").all()
print("PASS: Currency validation")

# Final summary
print("\n--- Validation Summary ---")
print("Total records:", len(parquet_df))
print(f"Total billing cost: ${parquet_cost:,.2f}")
print("All validation checks passed!")