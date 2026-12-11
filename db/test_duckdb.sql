DROP TABLE IF EXISTS test_costs;

CREATE TABLE test_costs (
    usage_date DATE,
    account_id VARCHAR,
    service    VARCHAR,
    cost       DECIMAL(12, 2)
);

INSERT INTO test_costs VALUES
    ('2026-12-01', 'acct-1', 'Compute',  120.50),
    ('2026-12-01', 'acct-1', 'Storage',   40.00),
    ('2026-12-02', 'acct-2', 'Compute',  200.75),
    ('2026-12-02', 'acct-2', 'Database',  90.10);