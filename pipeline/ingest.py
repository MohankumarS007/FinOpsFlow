import pandas as pd
from pathlib import Path

# Create a small sample dataset
data = {
    "ServiceName": [
        "Virtual Machines",
        "Blob Storage",
        "Azure Functions"
    ],
    "Quantity": [24, 100, 50],
    "PreTaxCost": [4.80, 2.30, 1.50],
    "Currency": ["USD", "USD", "USD"]
}

# Convert data into a DataFrame
df = pd.DataFrame(data)

# Locate the project's data folder
data_dir = Path(__file__).resolve().parent.parent / "data"
data_dir.mkdir(exist_ok=True)

# Save sample data as CSV
df.to_csv(data_dir / "test_azure.csv", index=False)

# Read the CSV file
df = pd.read_csv(data_dir / "test_azure.csv")

# Convert CSV data into Parquet
df.to_parquet(
    
    engine="pyarrow",
    index=False
)

print("CSV to Parquet conversion successful!")
print(df)