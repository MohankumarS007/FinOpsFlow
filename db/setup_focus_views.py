from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = PROJECT_ROOT / "db" / "finopsflow.duckdb"
FOCUS_DIR = PROJECT_ROOT / "data" / "processed" / "focus"
AWS_FILE = FOCUS_DIR / "aws_focus.parquet"
AZURE_FILE = FOCUS_DIR / "azure_focus.parquet"
UNIFIED_FILE = FOCUS_DIR / "unified_focus.parquet"


for path in (AWS_FILE, AZURE_FILE, UNIFIED_FILE):
    if not path.exists():
        raise FileNotFoundError(f"FOCUS Parquet not found: {path}")

with duckdb.connect(str(DB_FILE)) as con:
    con.execute(
        "CREATE OR REPLACE VIEW focus_aws AS "
        f"SELECT * FROM read_parquet('{AWS_FILE.as_posix()}')"
    )
    con.execute(
        "CREATE OR REPLACE VIEW focus_azure AS "
        f"SELECT * FROM read_parquet('{AZURE_FILE.as_posix()}')"
    )
    con.execute(
        "CREATE OR REPLACE VIEW focus_unified AS "
        f"SELECT * FROM read_parquet('{UNIFIED_FILE.as_posix()}')"
    )

    print("DuckDB FOCUS views: focus_aws, focus_azure, focus_unified")
    print("AWS rows:", con.execute("SELECT COUNT(*) FROM focus_aws").fetchone()[0])
    print("Azure rows:", con.execute("SELECT COUNT(*) FROM focus_azure").fetchone()[0])
    print("Unified rows:", con.execute("SELECT COUNT(*) FROM focus_unified").fetchone()[0])
