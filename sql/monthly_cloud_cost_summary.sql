-- Summarize monthly effective cloud cost by provider and currency, with the monthly total.
WITH provider_monthly_cost AS (
    SELECT date_trunc('month', ChargePeriodStart)::DATE AS billing_month,
           CloudProvider,
           BillingCurrency,
           SUM(EffectiveCost) AS provider_monthly_cost
    FROM int_unified_billing
    GROUP BY billing_month, CloudProvider, BillingCurrency
)
SELECT billing_month,
       CloudProvider,
       BillingCurrency,
       provider_monthly_cost,
       SUM(provider_monthly_cost) OVER (
           PARTITION BY billing_month, BillingCurrency
       ) AS monthly_total_cloud_cost
FROM provider_monthly_cost
ORDER BY billing_month, CloudProvider, BillingCurrency;
