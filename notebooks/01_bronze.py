# Databricks notebook source
# Bronze: load raw CSV files from a volume into Delta tables.
# Upload customers.csv, products.csv and orders.csv to the volume after running the first cell.

# COMMAND ----------

spark.sql("CREATE SCHEMA IF NOT EXISTS workspace.retail")
spark.sql("CREATE VOLUME IF NOT EXISTS workspace.retail.raw")

# COMMAND ----------

import os, sys
sys.path.append(os.path.abspath("../src"))
from retail_pipeline import bronze

for name in ("customers", "products", "orders"):
    df = bronze.read_raw(spark, f"/Volumes/workspace/retail/raw/{name}.csv")
    (bronze.add_metadata(df, f"{name}.csv")
        .write.mode("overwrite").saveAsTable(f"workspace.retail.bronze_{name}"))
    print(name, df.count())
