import time
import duckdb

con = duckdb.connect("db/finopsflow.duckdb")   # saved database file (git-ignored)

# Build the view and table
with open("db/setup_duckdb.sql") as f:
    start = time.perf_counter()
    con.execute(f.read())
    print(f"Setup took {time.perf_counter() - start:.2f} s\n")

# Run each baseline query and time it
with open("db/baseline_queries.sql") as f:
    queries = [q.strip() for q in f.read().split(";") if q.strip()]

for i, q in enumerate(queries, start=1):
    start = time.perf_counter()
    rows = con.execute(q).fetchall()
    elapsed = time.perf_counter() - start
    print(f"Query {i}: {len(rows)} rows returned in {elapsed:.3f} s")