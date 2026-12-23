CREATE OR REPLACE VIEW aws_billing AS
SELECT * FROM read_parquet('data/aws.parquet');

CREATE OR REPLACE VIEW azure_billing AS
SELECT * FROM read_parquet('data/azure.parquet');