import time
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = PROJECT_ROOT / "db" / "finopsflow.duckdb"

QUERIES = {
    "row_count": "SELECT COUNT(*) AS row_count FROM focus_unified",
    "daily": """
        SELECT CAST(ChargePeriodStart AS DATE) AS billing_date,
               SUM(EffectiveCost) AS effective_cost
        FROM focus_unified
        GROUP BY billing_date
    """,
    "monthly": """
        SELECT date_trunc('month', ChargePeriodStart) AS billing_month,
               SUM(EffectiveCost) AS effective_cost
        FROM focus_unified
        GROUP BY billing_month
    """,
    "account": """
        SELECT BillingAccountId, SUM(EffectiveCost) AS effective_cost
        FROM focus_unified
        GROUP BY BillingAccountId
    """,
    "service_category": """
        SELECT ServiceCategory, SUM(EffectiveCost) AS effective_cost
        FROM focus_unified
        GROUP BY ServiceCategory
    """,
}

with duckdb.connect(str(DB_FILE), read_only=True) as con:
    con.execute("SET threads TO 1")
    rows = con.execute("SELECT COUNT(*) FROM focus_unified").fetchone()[0]
    print(f"Dataset rows: {rows:,}")

    for label, query in QUERIES.items():
        con.execute(query).fetchall()
        timings = []
        result = None
        for _ in range(5):
            started = time.perf_counter()
            result = con.execute(query).fetchall()
            timings.append(time.perf_counter() - started)
        print(
            f"{label}: min={min(timings):.4f}s "
            f"mean={sum(timings) / 5:.4f}s "
            f"max={max(timings):.4f}s "
            f"result_rows={len(result)}"
        )
