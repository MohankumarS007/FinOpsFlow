import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)       # fixed seed = same data every run
n = 1_000_000

dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 700, n), unit="D")
accounts = rng.choice([f"acct-{i:02d}" for i in range(1, 21)], n)
services = rng.choice(["Compute", "Storage", "Database", "Network", "Analytics", "Monitoring"], n)
cost = np.round(rng.gamma(2.0, 15.0, n), 2)

df = pd.DataFrame({
    "usage_date": dates,
    "account_id": accounts,
    "service": services,
    "cost": cost,
})

os.makedirs("data/test", exist_ok=True)
df.to_parquet("data/test/test_costs.parquet", index=False)
print(len(df), "rows written")