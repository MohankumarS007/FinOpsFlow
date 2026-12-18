import glob, os
import duckdb

files = []
for pattern in ("**/*.parquet", "**/*.csv", "**/*.duckdb"):
    files += glob.glob(pattern, recursive=True)
files = sorted(f for f in files if ".venv" not in f)

if not files:
    print("No data files found. Run the generators first.")

for f in files:
    size = os.path.getsize(f)
    print("\n" + "=" * 60)
    print(f"{f}   ({size / 1e6:.1f} MB)")
    with open(f, "rb") as fh:
        start = fh.read(40)
    if start.startswith(b"version https://git-lfs"):
        print("  PROBLEM: Git LFS placeholder. Run: git lfs pull")
        continue
    path = f.replace("\\", "/")
    try:
        if f.endswith(".duckdb"):
            con = duckdb.connect(path, read_only=True)
            for (t,) in con.execute("show tables").fetchall():
                n = con.execute(f'select count(*) from "{t}"').fetchone()[0]
                print(f"  table {t}: {n:,} rows")
        else:
            reader = "read_parquet" if f.endswith(".parquet") else "read_csv_auto"
            con = duckdb.connect()
            n = con.execute(f"select count(*) from {reader}('{path}')").fetchone()[0]
            cols = con.execute(f"describe select * from {reader}('{path}')").fetchall()
            print(f"  rows: {n:,}   columns: {len(cols)}")
            print("  column names:", ", ".join(c[0] for c in cols[:8]), "..." if len(cols) > 8 else "")
    except Exception as e:
        print("  could not read:", e)