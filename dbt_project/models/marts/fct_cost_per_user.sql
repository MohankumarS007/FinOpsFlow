
with user_activity as (

    select
        usage_date,
        business_unit,
        user_type,
        sum(active_users) as active_users

    from {{ ref('stg_daily_active_users') }}

    group by
        usage_date,
        business_unit,
        user_type

),

user_totals as (

    select
        usage_date,
        business_unit,
        user_type,
        active_users,

        sum(active_users) over (
            partition by usage_date, business_unit
        ) as total_active_users

    from user_activity

),

cost_data as (

    select
        usage_date,
        business_unit,
        BillingCurrency,
        total_cloud_cost

    from {{ ref('int_daily_business_unit_cost') }}

    where BillingCurrency = 'USD'

)

select
    u.usage_date,
    u.business_unit,
    u.user_type,
    c.BillingCurrency,

    u.active_users,
    u.total_active_users,

    c.total_cloud_cost,

    c.total_cloud_cost
        * u.active_users
        / nullif(u.total_active_users, 0)
        as allocated_cloud_cost,

    (
        c.total_cloud_cost
        * u.active_users
        / nullif(u.total_active_users, 0)
    ) / nullif(u.active_users, 0)
        as cost_per_user

from user_totals u

inner join cost_data c
    on u.usage_date = c.usage_date
    and u.business_unit = c.business_unit
