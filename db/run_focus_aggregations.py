import time
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = PROJECT_ROOT / "db" / "finopsflow.duckdb"
SQL_FILE = PROJECT_ROOT / "sql" / "focus_aggregations.sql"

queries = [
    query.strip()
    for query in SQL_FILE.read_text(encoding="utf-8").split(";")
    if query.strip()
]

with duckdb.connect(str(DB_FILE), read_only=True) as con:
    for number, query in enumerate(queries, start=1):
        started = time.perf_counter()
        result = con.execute(query).fetchdf()
        elapsed = time.perf_counter() - started
        print(f"\nQuery {number} ({elapsed:.4f} s)")
        print(result.to_string(index=False))
