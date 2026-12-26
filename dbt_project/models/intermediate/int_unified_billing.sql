select * from {{ ref('stg_aws_billing') }}

union all

select * from {{ ref('stg_azure_billing') }}
