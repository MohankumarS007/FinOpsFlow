-- A VIEW reads the Parquet file every time you query it
CREATE OR REPLACE VIEW costs_view AS
SELECT * FROM read_parquet('data/test/test_costs.parquet');

-- A TABLE loads the data into DuckDB once, with the types we choose
CREATE OR REPLACE TABLE costs_table AS
SELECT
    CAST(usage_date AS DATE)    AS usage_date,
    account_id,
    service,
    CAST(cost AS DECIMAL(12,2)) AS cost
FROM read_parquet('data/test/test_costs.parquet');