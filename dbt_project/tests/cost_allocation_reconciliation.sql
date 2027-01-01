
with allocation_check as (

    select
        usage_date,
        business_unit,
        BillingCurrency,

        max(total_cloud_cost) as original_cloud_cost,

        sum(allocated_cloud_cost) as allocated_cloud_cost

    from {{ ref('fct_cost_per_user') }}

    group by
        usage_date,
        business_unit,
        BillingCurrency

)

select *

from allocation_check

where abs(original_cloud_cost - allocated_cloud_cost) > 0.01
