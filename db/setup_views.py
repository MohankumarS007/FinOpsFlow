
import duckdb
from pathlib import Path

# Connect to your existing database
con = duckdb.connect("db/finopsflow.duckdb")

# Locate Parquet files from the project root
aws_file = Path("data/test_aws.parquet").resolve()
azure_file = Path("data/azure.parquet").resolve()

# Check that files exist
if not aws_file.exists():
    raise FileNotFoundError(f"AWS file not found: {aws_file}")

if not azure_file.exists():
    raise FileNotFoundError(f"Azure file not found: {azure_file}")

# Create AWS view
con.execute(f"""
    CREATE OR REPLACE VIEW aws_billing AS
    SELECT *
    FROM read_parquet('{aws_file.as_posix()}')
""")

# Create Azure view
con.execute(f"""
    CREATE OR REPLACE VIEW azure_billing AS
    SELECT *
    FROM read_parquet('{azure_file.as_posix()}')
""")

print("AWS and Azure views created successfully!")

# Verify both views
print("\nDatabase tables and views:")
print(con.execute("SHOW TABLES").fetchdf())

print("\nAWS row count:")
print(con.execute(
    "SELECT COUNT(*) FROM aws_billing"
).fetchone()[0])

print("\nAzure row count:")
print(con.execute(
    "SELECT COUNT(*) FROM azure_billing"
).fetchone()[0])

con.close()
