"""Member 1: synthetic AWS Cost & Usage Report (CUR) generator.

    python pipeline/generate_aws.py --rows 1000        # tiny sample
    python pipeline/generate_aws.py --rows 1000000     # 1 million
    python pipeline/generate_aws.py --rows 10000000    # 10 million

Data is written in chunks, so memory stays small at any size.
"""
import argparse, os, time
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq

RES = 60                      # resources (10 per service)
# service: (usage type, unit, price per unit, typical daily cost per resource in USD)
SERVICES = {
    "AmazonEC2":        ("BoxUsage:m5.large",          "Hrs",   0.096,      400),
    "AmazonRDS":        ("InstanceUsage:db.m5.large",  "Hrs",   0.171,      300),
    "AmazonS3":         ("TimedStorage-ByteHrs",       "GB-Mo", 0.023,       60),
    "AWSLambda":        ("Lambda-GB-Second",           "Lambda-GB-Second", 0.0000167, 40),
    "AmazonVPC":        ("NatGateway-Hours",           "Hrs",   0.045,       25),
    "AmazonCloudFront": ("DataTransfer-Out-Bytes",     "GB",    0.085,       50),
}
SPIKES = [(6, 100), (13, 130), (20, 170)]     # (resource number, day number): 5x cost for one day
LIFT_FROM_DAY = 150                           # "bad deployment": compute costs 1.4x from this day

def main(rows, days=180, seed=42, out="data/aws.parquet"):
    t0, rng = time.time(), np.random.default_rng(seed)
    codes = list(SERVICES)
    svc = np.arange(RES) % 6                                   # service index of each resource
    utype = np.array([SERVICES[c][0] for c in codes])
    unit = np.array([SERVICES[c][1] for c in codes])
    rate = np.array([SERVICES[c][2] for c in codes])
    base = np.array([SERVICES[c][3] for c in codes])[svc] * (0.8 + 0.1 * (np.arange(RES) // 6 % 5))
    reserved_res = np.isin(svc, [0, 1]) & (np.arange(RES) // 6 % 2 == 0)   # reserved EC2/RDS
    rid = np.array(["i-0" + "".join(rng.choice(list("0123456789abcdef"), 16)) for _ in range(RES)])
    acct = np.array(["482910557301", "715502839146", "630184927755"])
    region = np.array(["us-east-1", "us-west-2", "eu-west-1", "ap-south-1"])
    units = np.array(["Platform", "Product", "Data"])
    start = pd.Timestamp("2026-01-01")

    k = max(rows // (days * RES), 1)                           # rows per resource per day
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    writer, total, step = None, 0, max(1, 400_000 // (RES * k))
    for d0 in range(0, days, step):
        d, r, j = [a.ravel() for a in np.meshgrid(np.arange(d0, min(d0 + step, days)),
                                                  np.arange(RES), np.arange(k), indexing="ij")]
        n, s = len(d), svc[r]
        daily = base[r] * np.where(np.isin(s, [0, 3]) & (d >= LIFT_FROM_DAY), 1.4, 1.0)
        for sr, sd in SPIKES:
            daily = np.where((r == sr) & (d == sd), daily * 5, daily)
        amount = daily / k / rate[s] * rng.uniform(0.9, 1.1, n)     # usage quantity
        cost = amount * rate[s]
        res = reserved_res[r]
        t = start + pd.to_timedelta(d, "D") + pd.to_timedelta(j % 24, "h")
        df = pd.DataFrame({
            "bill/BillingPeriodStartDate": t.to_period("M").to_timestamp(),
            "lineItem/UsageStartDate": t,
            "lineItem/UsageEndDate": t + pd.Timedelta(hours=1),
            "bill/PayerAccountId": "482910557301",
            "lineItem/UsageAccountId": acct[r % 3],
            "lineItem/ProductCode": np.array(codes)[s],
            "lineItem/UsageType": utype[s],
            "lineItem/ResourceId": rid[r],
            "product/region": region[r % 4],
            "lineItem/LineItemType": np.where(res, "DiscountedUsage", "Usage"),
            "lineItem/UsageAmount": amount,
            "pricing/unit": unit[s],
            "lineItem/UnblendedRate": rate[s],
            "lineItem/UnblendedCost": np.where(res, 0.0, cost),
            "lineItem/BlendedCost": np.where(res, 0.0, cost * rng.uniform(0.97, 1.03, n)),
            "reservation/EffectiveCost": np.where(res, cost * 0.6, 0.0),
            "lineItem/CurrencyCode": "USD",
            "business_unit": units[r % 3],
        })
        tbl = pa.Table.from_pandas(df, preserve_index=False)
        writer = writer or pq.ParquetWriter(out, tbl.schema)
        writer.write_table(tbl); total += n
    writer.close()
    mb = os.path.getsize(out) / 1e6
    print(f"{out}: {total:,} rows, {mb:.0f} MB, {time.time()-t0:.1f}s")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--rows", type=int, default=1_000_000)
    p.add_argument("--days", type=int, default=180)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--out", default="data/aws.parquet")
    a = p.parse_args(); main(a.rows, a.days, a.seed, a.out)
