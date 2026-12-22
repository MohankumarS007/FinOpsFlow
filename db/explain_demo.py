import duckdb

con = duckdb.connect("db/finopsflow.duckdb")
result = con.execute("""
    EXPLAIN ANALYZE
    SELECT date_trunc('month', usage_date) AS month, SUM(cost)
    FROM costs_10m
    GROUP BY month
""").fetchall()
print(result[0][1])