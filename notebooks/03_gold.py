# Databricks notebook source
# Gold: build the star schema and run data quality checks.

# COMMAND ----------

import os, sys
sys.path.append(os.path.abspath("../src"))
from retail_pipeline import gold, quality

S = "workspace.retail"
orders = spark.table(f"{S}.silver_orders")
products = spark.table(f"{S}.silver_products")
customers = spark.table(f"{S}.silver_customers")
dates = gold.dim_date(orders)
fact = gold.fact_sales(orders, products)

# Check first, so bad data never reaches the gold tables.
quality.run_checks(fact, customers, products, dates)

for df, name in [(fact, "fact_sales"), (dates, "dim_date"),
                 (customers, "dim_customer"), (products, "dim_product")]:
    df.write.mode("overwrite").saveAsTable(f"{S}.{name}")

# COMMAND ----------

# MAGIC %md
# MAGIC Now open the SQL editor, run `USE workspace.retail;` and try the queries in `sql/analysis_queries.sql`.
