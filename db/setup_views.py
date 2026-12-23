
import duckdb
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = PROJECT_ROOT / "db" / "finopsflow.duckdb"
AWS_FILE = PROJECT_ROOT / "data" / "processed" / "aws" / "aws.parquet"
AZURE_FILE = PROJECT_ROOT / "data" / "processed" / "azure" / "azure.parquet"

if not AWS_FILE.exists():
    raise FileNotFoundError(f"AWS file not found: {AWS_FILE}")
if not AZURE_FILE.exists():
    raise FileNotFoundError(f"Azure file not found: {AZURE_FILE}")

con = duckdb.connect(str(DB_FILE))
con.execute(
    "CREATE OR REPLACE VIEW aws_billing AS "
    f"SELECT * FROM read_parquet('{AWS_FILE.as_posix()}')"
)
con.execute(
    "CREATE OR REPLACE VIEW azure_billing AS "
    f"SELECT * FROM read_parquet('{AZURE_FILE.as_posix()}')"
)

print(f"Connected AWS view to: {AWS_FILE.relative_to(PROJECT_ROOT)}")
print(f"Connected Azure view to: {AZURE_FILE.relative_to(PROJECT_ROOT)}")
print("Database views:")
print(con.execute("SHOW TABLES").fetchdf())
print("AWS row count:", con.execute("SELECT COUNT(*) FROM aws_billing").fetchone()[0])
print("Azure row count:", con.execute("SELECT COUNT(*) FROM azure_billing").fetchone()[0])
con.close()
