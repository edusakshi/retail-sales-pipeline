# Databricks notebook source
# Silver: clean the data and keep rejected rows.

# COMMAND ----------

import os, sys
sys.path.append(os.path.abspath("../src"))
from retail_pipeline import silver

S = "workspace.retail"
customers = silver.clean_customers(spark.table(f"{S}.bronze_customers"))
products = silver.clean_products(spark.table(f"{S}.bronze_products"))
valid, rejected = silver.clean_orders(spark.table(f"{S}.bronze_orders"), customers, products)

for df, name in [(customers, "customers"), (products, "products"),
                 (valid, "orders"), (rejected, "rejected_orders")]:
    df.write.mode("overwrite").saveAsTable(f"{S}.silver_{name}")

# COMMAND ----------

display(spark.table(f"{S}.silver_rejected_orders").groupBy("reject_reason").count())
