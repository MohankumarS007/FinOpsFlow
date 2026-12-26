select *
from {{ ref('int_unified_billing') }}
where
    BillingAccountId is null
    or ChargePeriodStart is null
    or EffectiveCost is null
    or BillingCurrency is null
