from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = PROJECT_ROOT / "db" / "finopsflow.duckdb"
query = """
    EXPLAIN ANALYZE
    SELECT date_trunc('month', "lineItem/UsageStartDate") AS month,
           SUM("lineItem/UnblendedCost") AS total_spend
    FROM aws_billing
    GROUP BY month
    ORDER BY month
"""

with duckdb.connect(str(DB_FILE), read_only=True) as connection:
    for row in connection.execute(query).fetchall():
        print(str(row[1]).encode("ascii", "replace").decode("ascii"))