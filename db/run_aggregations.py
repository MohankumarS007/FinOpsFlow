
import duckdb
import time

# Connect to database
con = duckdb.connect("db/finopsflow.duckdb")

queries = {
    "AWS Total Spend": """
        SELECT
            SUM("lineItem/UnblendedCost") AS total_spend
        FROM aws_billing
    """,

    "Azure Total Spend": """
        SELECT
            SUM(PreTaxCost) AS total_spend
        FROM azure_billing
    """,

    "AWS Spend by Date": """
        SELECT
            CAST("lineItem/UsageStartDate" AS DATE) AS usage_date,
            SUM("lineItem/UnblendedCost") AS total_spend
        FROM aws_billing
        GROUP BY usage_date
        ORDER BY usage_date
    """,

    "AWS Spend by Account": """
        SELECT
            "lineItem/UsageAccountId" AS account_id,
            SUM("lineItem/UnblendedCost") AS total_spend
        FROM aws_billing
        GROUP BY account_id
        ORDER BY total_spend DESC
    """,

    "AWS Spend by Service": """
        SELECT
            "lineItem/ProductCode" AS service,
            SUM("lineItem/UnblendedCost") AS total_spend
        FROM aws_billing
        GROUP BY service
        ORDER BY total_spend DESC
    """,

    "Azure Spend by Date": """
        SELECT
            BillingDate,
            SUM(PreTaxCost) AS total_spend
        FROM azure_billing
        GROUP BY BillingDate
        ORDER BY BillingDate
    """,

    "Azure Spend by Subscription": """
        SELECT
            SubscriptionId,
            SUM(PreTaxCost) AS total_spend
        FROM azure_billing
        GROUP BY SubscriptionId
        ORDER BY total_spend DESC
    """,

    "Azure Spend by Service": """
        SELECT
            ServiceName,
            SUM(PreTaxCost) AS total_spend
        FROM azure_billing
        GROUP BY ServiceName
        ORDER BY total_spend DESC
    """
}

for name, query in queries.items():

    print("\n" + "=" * 55)
    print(name)
    print("=" * 55)

    start = time.perf_counter()

    result = con.execute(query).fetchdf()

    elapsed = time.perf_counter() - start

    print(result.to_string(index=False))

    print("\nExecution time:",
          round(elapsed, 4), "seconds")

con.close()
