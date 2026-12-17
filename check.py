import pandas as pd

df = pd.read_parquet("data/aws.parquet")
print(df.head())
print(len(df))
print(df["lineItem/ProductCode"].value_counts())