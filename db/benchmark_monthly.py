import time
import duckdb

con = duckdb.connect("db/finopsflow.duckdb")

with open("db/setup_10m.sql") as f:
    start = time.perf_counter()
    con.execute(f.read())
    print(f"Load took {time.perf_counter() - start:.2f} s")

print("Row count:", con.execute("SELECT COUNT(*) FROM costs_10m").fetchone()[0])

query = """
    SELECT date_trunc('month', usage_date) AS month, SUM(cost) AS total_cost
    FROM costs_10m
    GROUP BY month
    ORDER BY month
"""

times = []
for run in range(5):
    start = time.perf_counter()
    con.execute(query).fetchall()
    times.append(time.perf_counter() - start)
    print(f"Run {run + 1}: {times[-1]:.3f} s")

print(f"Fastest: {min(times):.3f} s | Slowest: {max(times):.3f} s")