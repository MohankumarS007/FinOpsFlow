# dbt Models

The dbt project is `dbt_project/` and uses dbt-duckdb 1.12.0 with dbt-core 1.12.8.
The development profile connects to `db/finopsflow.duckdb`.

## Models

Staging:

- `stg_aws_billing`
- `stg_azure_billing`

Intermediate:

- `int_unified_billing`

Marts:

- `fct_daily_cloud_cost`
- `fct_account_cloud_cost`
- `fct_service_category_cost`

The staging models read the provider FOCUS Parquets. The intermediate model unions both providers.
The marts aggregate effective cost by day/provider/currency, account/subaccount/provider/currency,
and service category/service/provider/currency.

## Tests

Schema tests verify required fields, provider values, and not-null cost/currency columns.
`focus_required_fields.sql` checks that account, charge start, effective cost, and currency are
populated in the unified intermediate model.

## Execution

```powershell
.\.venv\Scripts\dbt.exe debug --project-dir dbt_project --profiles-dir dbt_project
.\.venv\Scripts\dbt.exe run --project-dir dbt_project --profiles-dir dbt_project
.\.venv\Scripts\dbt.exe test --project-dir dbt_project --profiles-dir dbt_project
```

Actual execution:

- 6 models completed successfully.
- 11 data tests passed.
- `int_unified_billing` materialized 1,987,200 rows.
