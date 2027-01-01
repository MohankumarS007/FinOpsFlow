select
    cast(usage_date as date) as usage_date,
    business_unit,
    user_type,
    cast(active_users as integer) as active_users

from read_csv_auto('{{ var("telemetry_file") }}', header = true)