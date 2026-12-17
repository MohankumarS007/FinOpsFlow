import duckdb

# Open an in-memory database (nothing is saved to disk)
con = duckdb.connect()

# Read the SQL file and run it to build the table
with open("db/test_duckdb.sql") as f:
    con.execute(f.read())

# Query 1: total cost per service
con.sql("""
    SELECT service, SUM(cost) AS total_cost
    FROM test_costs
    GROUP BY service
    ORDER BY total_cost DESC
""").show()