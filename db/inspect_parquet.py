
import duckdb
import os

# Connect to DuckDB
con = duckdb.connect("db/finopsflow.duckdb")

# Member 2's current Parquet files
files = {
    "AWS": "data/test_aws.parquet",
    "Azure": "data/azure.parquet"
}

for name, file_path in files.items():

    print("\n" + "=" * 50)
    print(name, "DATASET")
    print("=" * 50)

    if not os.path.exists(file_path):
        print("File not found:", file_path)
        continue

    # Check column names and data types
    schema = con.execute(
        f"DESCRIBE SELECT * FROM read_parquet('{file_path}')"
    ).fetchdf()

    print("\nCOLUMN NAMES AND DATA TYPES:")
    print(schema.to_string(index=False))

    # Check number of records
    count = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{file_path}')"
    ).fetchone()[0]

    print("\nTOTAL ROWS:", count)

    # Display first five records
    print("\nSAMPLE DATA:")
    sample = con.execute(
        f"SELECT * FROM read_parquet('{file_path}') LIMIT 5"
    ).fetchdf()

    print(sample.to_string(index=False))

con.close()
