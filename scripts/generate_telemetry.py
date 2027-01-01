
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw" / "telemetry"
OUTPUT_FILE = OUTPUT_DIR / "daily_active_users.csv"

START_DATE = "2026-01-01"
DAYS = 180
SEED = 42

BUSINESS_UNITS = {
    "Platform": {"Premium": 200, "Standard": 800},
    "Product": {"Premium": 150, "Standard": 650},
    "Data": {"Premium": 100, "Standard": 400},
}


def generate_telemetry():
    rng = np.random.default_rng(SEED)

    dates = pd.date_range(
        start=START_DATE,
        periods=DAYS,
        freq="D"
    )

    records = []

    for business_unit, user_types in BUSINESS_UNITS.items():
        for user_type, base_users in user_types.items():
            for day_number, current_date in enumerate(dates):
                growth = 1 + (day_number * 0.0005)
                variation = rng.uniform(0.97, 1.03)

                active_users = round(
                    base_users * growth * variation
                )

                records.append({
                    "usage_date": current_date.strftime("%Y-%m-%d"),
                    "business_unit": business_unit,
                    "user_type": user_type,
                    "active_users": active_users,
                })

    df = pd.DataFrame(records)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)

    print("\n--- TELEMETRY DATA GENERATION SUMMARY ---")
    print(f"Total records: {len(df):,}")
    print(f"Total days: {df['usage_date'].nunique()}")
    print(f"Business units: {df['business_unit'].nunique()}")
    print(f"User types: {df['user_type'].nunique()}")
    print(f"Output file: {OUTPUT_FILE}")

    print("\nSample records:")
    print(df.head(10).to_string(index=False))

    print("\nTelemetry dataset generated successfully!")


if __name__ == "__main__":
    generate_telemetry()
