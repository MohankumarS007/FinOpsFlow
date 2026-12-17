CREATE OR REPLACE TABLE costs_10m AS
SELECT
    CAST(usage_date AS DATE)    AS usage_date,
    account_id,
    service,
    CAST(cost AS DECIMAL(12,2)) AS cost
FROM read_parquet('data/test/big/*.parquet');