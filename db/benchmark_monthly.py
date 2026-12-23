import time
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = PROJECT_ROOT / "db" / "finopsflow.duckdb"
QUERIES = {
    "AWS monthly spend": """
        SELECT date_trunc('month', "lineItem/UsageStartDate") AS month,
               SUM("lineItem/UnblendedCost") AS total_cost
        FROM aws_billing
        GROUP BY month
        ORDER BY month
    """,
    "Azure monthly spend": """
        SELECT date_trunc('month', BillingDate) AS month,
               SUM(PreTaxCost) AS total_cost
        FROM azure_billing
        GROUP BY month
        ORDER BY month
    """,
}

with duckdb.connect(str(DB_FILE), read_only=True) as connection:
    for label, query in QUERIES.items():
        connection.execute(query).fetchall()
        timings = []
        for _ in range(5):
            started = time.perf_counter()
            connection.execute(query).fetchall()
            timings.append(time.perf_counter() - started)
        print(
            f"{label}: min={min(timings):.4f}s, "
            f"mean={sum(timings) / len(timings):.4f}s, "
            f"max={max(timings):.4f}s (5 warm runs)"
        )