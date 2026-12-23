import argparse
import pandas as pd
import numpy as np
from pathlib import Path

# Dataset configuration
DAYS = 180
RESOURCES = 60
START_DATE = "2026-01-01"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw" / "azure"

# Service, category, unit, price, typical daily cost
SERVICES = [
    ("Virtual Machines", "Compute", "Hours", 0.096, 400),
    ("SQL Database", "Database", "Hours", 0.171, 300),
    ("Blob Storage", "Storage", "GB-Month", 0.023, 60),
    ("Azure Functions", "Compute", "GB-Second", 0.000016, 40),
    ("Virtual Network", "Networking", "Hours", 0.045, 25),
    ("Azure CDN", "Networking", "GB", 0.085, 50)
]

# Resource number and day number for cost spikes
SPIKES = [(6, 100), (13, 130), (20, 170)]

# Sustained compute cost increase
LIFT_FROM_DAY = 150


def generate_azure(rows, seed=42):

    rng = np.random.default_rng(seed)

    # Ensure consistent daily resource coverage
    k = max(rows // (DAYS * RESOURCES), 1)

    day, resource, record = [
        a.ravel()
        for a in np.meshgrid(
            np.arange(DAYS),
            np.arange(RESOURCES),
            np.arange(k),
            indexing="ij"
        )
    ]

    n = len(day)
    service = resource % 6

    names = np.array([s[0] for s in SERVICES])
    categories = np.array([s[1] for s in SERVICES])
    units = np.array([s[2] for s in SERVICES])
    rates = np.array([s[3] for s in SERVICES])
    base_costs = np.array([s[4] for s in SERVICES])

    daily_cost = base_costs[service].astype(float)

    # Introduce 40% increase in compute costs
    compute = np.isin(service, [0, 3])

    daily_cost = np.where(
        compute & (day >= LIFT_FROM_DAY),
        daily_cost * 1.4,
        daily_cost
    )

    # Introduce five-times cost spikes
    for resource_id, spike_day in SPIKES:

        daily_cost = np.where(
            (resource == resource_id) & (day == spike_day),
            daily_cost * 5,
            daily_cost
        )

    # Generate usage and calculate cost
    quantity = (
        daily_cost / k / rates[service]
        * rng.uniform(0.9, 1.1, n)
    )

    cost = quantity * rates[service]

    dates = (
        pd.Timestamp(START_DATE)
        + pd.to_timedelta(day, unit="D")
    )

    subscriptions = np.array([
        "sub-001", "sub-002", "sub-003"
    ])

    locations = np.array([
        "eastus", "westus", "centralindia"
    ])

    business_units = np.array([
        "Platform", "Product", "Data"
    ])

    resource_ids = np.array([
        f"azure-resource-{i:03d}"
        for i in range(RESOURCES)
    ])

    df = pd.DataFrame({
        "SubscriptionId": subscriptions[(resource // 6) % 3],
        "BillingDate": dates.strftime("%Y-%m-%d"),
        "ServiceName": names[service],
        "MeterCategory": categories[service],
        "ResourceId": resource_ids[resource],
        "ResourceLocation": locations[(resource // 6) % 3],
        "Quantity": quantity.round(6),
        "UnitOfMeasure": units[service],
        "UnitPrice": rates[service],
        "PreTaxCost": cost.round(6),
        "Currency": "USD",
        "business_unit": business_units[(resource // 6) % 3]
    })

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(DATA_DIR / "azure.csv", index=False)

    print("Azure dataset generated successfully!")
    print("Requested rows:", rows)
    print("Actual rows:", len(df))
    print("Total columns:", len(df.columns))
    print("Total resources:", df["ResourceId"].nunique())
    print(f"Total cost: ${df['PreTaxCost'].sum():,.2f}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--rows", type=int, default=1_000_000
    )

    parser.add_argument(
        "--seed", type=int, default=42
    )

    args = parser.parse_args()

    generate_azure(args.rows, args.seed)