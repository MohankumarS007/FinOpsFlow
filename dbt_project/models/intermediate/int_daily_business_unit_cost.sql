
select
    cast(ChargePeriodStart as date) as usage_date,
    business_unit,
    BillingCurrency,
    sum(EffectiveCost) as total_cloud_cost

from {{ ref('int_unified_billing') }}

where business_unit is not null

group by
    cast(ChargePeriodStart as date),
    business_unit,
    BillingCurrency
