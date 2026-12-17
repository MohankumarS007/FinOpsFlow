import pandas as pd
import numpy as np
from pathlib import Path

# Dataset configuration
ROWS = 1000
DAYS = 180
START_DATE = "2026-01-01"

rng = np.random.default_rng(42)

# Azure services and hypothetical pricing
services = {
    "Virtual Machines": ("Compute", "Hours", 0.096),
    "SQL Database": ("Database", "Hours", 0.171),
    "Blob Storage": ("Storage", "GB-Month", 0.023),
    "Azure Functions": ("Compute", "GB-Second", 0.000016),
    "Virtual Network": ("Networking", "Hours", 0.045),
    "Azure CDN": ("Networking", "GB", 0.085)
}

records = []

for i in range(ROWS):

    resource = int(rng.integers(0, 60))
    service = list(services)[resource % 6]

    category, unit, rate = services[service]

    quantity = round(rng.uniform(1, 100), 2)
    cost = round(quantity * rate, 6)

    billing_date = (
        pd.Timestamp(START_DATE)
        + pd.Timedelta(days=int(rng.integers(0, DAYS)))
    )

    records.append({
        "SubscriptionId": f"sub-{resource % 3 + 1:03d}",
        "BillingDate": billing_date.strftime("%Y-%m-%d"),
        "ServiceName": service,
        "MeterCategory": category,
        "ResourceId": f"azure-resource-{resource:03d}",
        "ResourceLocation": [
            "eastus", "westus", "centralindia"
        ][resource % 3],
        "Quantity": quantity,
        "UnitOfMeasure": unit,
        "UnitPrice": rate,
        "PreTaxCost": cost,
        "Currency": "USD",
        "business_unit": [
            "Platform", "Product", "Data"
        ][resource % 3]
    })

# Convert records into a DataFrame
df = pd.DataFrame(records)

# Locate the data folder
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# Save the Azure dataset
df.to_csv(DATA_DIR / "azure.csv", index=False)

print("Azure dataset generated successfully!")
print("Total rows:", len(df))
print("Total columns:", len(df.columns))
print(df.head())