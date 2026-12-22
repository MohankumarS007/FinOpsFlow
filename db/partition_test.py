import time
import duckdb

con = duckdb.connect("db/finopsflow.duckdb")

# Write the data out partitioned by year and month
con.execute("""
    COPY (
        SELECT *, year(usage_date) AS year, month(usage_date) AS month
        FROM costs_10m
    ) TO 'data/test/partitioned' (FORMAT PARQUET, PARTITION_BY (year, month), OVERWRITE_OR_IGNORE)
""")
print("Partitioned files written")

def timed(label, sql):
    best = None
    for _ in range(3):
        start = time.perf_counter()
        con.execute(sql).fetchall()
        t = time.perf_counter() - start
        best = t if best is None else min(best, t)
    print(f"{label}: {best:.3f} s")

# Query ONE month: partitioned files vs the plain table
timed("One month, plain table",
      "SELECT SUM(cost) FROM costs_10m WHERE usage_date >= '2025-06-01' AND usage_date < '2025-07-01'")
timed("One month, partitioned files",
      "SELECT SUM(cost) FROM read_parquet('data/test/partitioned/*/*/*.parquet', hive_partitioning=true) WHERE year = 2025 AND month = 6")

con.execute("CREATE OR REPLACE TABLE costs_sorted AS SELECT * FROM costs_10m ORDER BY usage_date")

timed("One month, unsorted table",
      "SELECT SUM(cost) FROM costs_10m WHERE usage_date >= '2025-06-01' AND usage_date < '2025-07-01'")
timed("One month, sorted table",
      "SELECT SUM(cost) FROM costs_sorted WHERE usage_date >= '2025-06-01' AND usage_date < '2025-07-01'")