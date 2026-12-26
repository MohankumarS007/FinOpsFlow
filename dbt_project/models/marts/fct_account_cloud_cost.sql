select
    BillingAccountId,
    SubAccountId,
    CloudProvider,
    BillingCurrency,
    sum(EffectiveCost) as effective_cost
from {{ ref('int_unified_billing') }}
group by 1, 2, 3, 4
