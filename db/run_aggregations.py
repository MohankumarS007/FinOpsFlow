
import time
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = PROJECT_ROOT / "db" / "finopsflow.duckdb"
SQL_FILE = PROJECT_ROOT / "sql" / "baseline_queries.sql"

with SQL_FILE.open(encoding="utf-8") as sql_file:
    queries = [query.strip() for query in sql_file.read().split(";") if query.strip()]

with duckdb.connect(str(DB_FILE)) as connection:
    for number, query in enumerate(queries, start=1):
        started = time.perf_counter()
        result = connection.execute(query).fetchdf()
        elapsed = time.perf_counter() - started
        print(f"\nQuery {number} ({elapsed:.4f} s)")
        print(result.to_string(index=False))
