import duckdb
con = duckdb.connect()
print(con.execute("""
  select min("lineItem/UsageStartDate") first_day,
         max("lineItem/UsageStartDate") last_day,
         round(sum("lineItem/UnblendedCost" + "reservation/EffectiveCost")) total_cost
  from read_parquet('data/aws.parquet')""").df())
print(con.execute("""
  select min(BillingDate) first_day, max(BillingDate) last_day
  from read_parquet('data/azure.parquet')""").df())