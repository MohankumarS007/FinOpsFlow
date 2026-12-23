-- AWS baseline aggregations
SELECT SUM("lineItem/UnblendedCost") AS total_aws_spend FROM aws_billing;
SELECT CAST("lineItem/UsageStartDate" AS DATE) AS usage_date,
       SUM("lineItem/UnblendedCost") AS total_spend
FROM aws_billing
GROUP BY usage_date
ORDER BY usage_date;
SELECT "lineItem/UsageAccountId" AS account_id,
       SUM("lineItem/UnblendedCost") AS total_spend
FROM aws_billing
GROUP BY account_id
ORDER BY total_spend DESC;
SELECT "lineItem/ProductCode" AS service,
       SUM("lineItem/UnblendedCost") AS total_spend
FROM aws_billing
GROUP BY service
ORDER BY total_spend DESC;
SELECT "product/region" AS region,
       SUM("lineItem/UnblendedCost") AS total_spend
FROM aws_billing
GROUP BY region
ORDER BY total_spend DESC;
SELECT business_unit,
       SUM("lineItem/UnblendedCost") AS total_spend
FROM aws_billing
GROUP BY business_unit
ORDER BY total_spend DESC;

-- Azure baseline aggregations
SELECT SUM(PreTaxCost) AS total_azure_spend FROM azure_billing;
SELECT BillingDate,
       SUM(PreTaxCost) AS total_spend
FROM azure_billing
GROUP BY BillingDate
ORDER BY BillingDate;
SELECT SubscriptionId,
       SUM(PreTaxCost) AS total_spend
FROM azure_billing
GROUP BY SubscriptionId
ORDER BY total_spend DESC;
SELECT ServiceName AS service,
       SUM(PreTaxCost) AS total_spend
FROM azure_billing
GROUP BY service
ORDER BY total_spend DESC;
SELECT ResourceLocation AS location,
       SUM(PreTaxCost) AS total_spend
FROM azure_billing
GROUP BY location
ORDER BY total_spend DESC;
SELECT business_unit,
       SUM(PreTaxCost) AS total_spend
FROM azure_billing
GROUP BY business_unit
ORDER BY total_spend DESC;