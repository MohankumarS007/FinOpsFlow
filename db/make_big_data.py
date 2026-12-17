import os
import numpy as np
import pandas as pd

os.makedirs("data/test/big", exist_ok=True)

n = 1_000_000
accounts_list = [f"acct-{i:02d}" for i in range(1, 21)]
services_list = ["Compute", "Storage", "Database", "Network", "Analytics", "Monitoring"]

for part in range(10):
    rng = np.random.default_rng(part)             # different seed per file
    dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 700, n), unit="D")
    df = pd.DataFrame({
        "usage_date": dates,
        "account_id": rng.choice(accounts_list, n),
        "service": rng.choice(services_list, n),
        "cost": np.round(rng.gamma(2.0, 15.0, n), 2),
    })
    df.to_parquet(f"data/test/big/part_{part:02d}.parquet", index=False)
    print(f"part {part} written")