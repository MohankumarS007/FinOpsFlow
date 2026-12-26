-- Total cloud spending
SELECT SUM(EffectiveCost) AS total_effective_cost
FROM focus_unified;

-- Daily EffectiveCost
SELECT CAST(ChargePeriodStart AS DATE) AS billing_date,
       SUM(EffectiveCost) AS effective_cost
FROM focus_unified
GROUP BY billing_date
ORDER BY billing_date;

-- Monthly EffectiveCost
SELECT date_trunc('month', ChargePeriodStart) AS billing_month,
       SUM(EffectiveCost) AS effective_cost
FROM focus_unified
GROUP BY billing_month
ORDER BY billing_month;

-- EffectiveCost by BillingAccountId
SELECT BillingAccountId,
       SUM(EffectiveCost) AS effective_cost
FROM focus_unified
GROUP BY BillingAccountId
ORDER BY effective_cost DESC;

-- EffectiveCost by ServiceCategory
SELECT ServiceCategory,
       SUM(EffectiveCost) AS effective_cost
FROM focus_unified
GROUP BY ServiceCategory
ORDER BY effective_cost DESC;

-- EffectiveCost by CloudProvider
SELECT CloudProvider,
       SUM(EffectiveCost) AS effective_cost
FROM focus_unified
GROUP BY CloudProvider
ORDER BY effective_cost DESC;

-- EffectiveCost by Region
SELECT Region,
       SUM(EffectiveCost) AS effective_cost
FROM focus_unified
GROUP BY Region
ORDER BY effective_cost DESC;

-- AWS versus Azure cost comparison
SELECT CloudProvider,
       SUM(EffectiveCost) AS effective_cost
FROM focus_unified
WHERE CloudProvider IN ('AWS', 'Azure')
GROUP BY CloudProvider
ORDER BY effective_cost DESC;
