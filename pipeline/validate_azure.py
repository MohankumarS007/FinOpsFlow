import pandas as pd
import numpy as np
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Read both datasets
csv_df = pd.read_csv(DATA_DIR / "azure.csv")
parquet_df = pd.read_parquet(DATA_DIR / "azure.parquet")

print("Starting Azure data validation...\n")

# 1. Row count validation
assert len(csv_df) == len(parquet_df), "Row count mismatch!"
print("PASS: Row count validation")

# 2. Missing values validation
assert not parquet_df.isnull().any().any(), "Missing values found!"
print("PASS: No missing values")

# 3. Data type validation
for column in ["Quantity", "UnitPrice", "PreTaxCost"]:
    assert pd.api.types.is_numeric_dtype(
        parquet_df[column]
    ), f"Invalid data type: {column}"

    assert np.isfinite(parquet_df[column]).all(), \
        f"Invalid numeric value: {column}"

dates = pd.to_datetime(
    parquet_df["BillingDate"],
    errors="coerce"
)

assert dates.notna().all(), "Invalid billing dates!"
print("PASS: Data type and date validation")

# 4. Negative cost and quantity validation
assert (parquet_df["PreTaxCost"] >= 0).all(), "Negative costs found!"
assert (parquet_df["Quantity"] >= 0).all(), "Negative quantity found!"
print("PASS: No negative costs or quantities")

# 5. Resource ID validation
assert parquet_df["ResourceId"].str.strip().ne("").all(), \
    "Empty resource IDs found!"

print("PASS: Resource ID validation")

# 6. Total cost preservation
csv_cost = csv_df["PreTaxCost"].sum()
parquet_cost = parquet_df["PreTaxCost"].sum()

assert np.isclose(
    csv_cost, parquet_cost, rtol=0, atol=0.000001
), "Total cost mismatch!"

print("PASS: Total billing cost preserved")

# 7. Currency validation
assert (parquet_df["Currency"] == "USD").all(), \
    "Unexpected currency found!"

print("PASS: Currency validation")

# Final summary
print("\n--- Validation Summary ---")
print("Total records:", len(parquet_df))
print(f"Total billing cost: ${parquet_cost:,.2f}")
print("All validation checks passed!")