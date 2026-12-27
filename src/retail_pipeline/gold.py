"""Gold layer: star schema with one fact table and three dimensions."""
from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def dim_date(orders: DataFrame) -> DataFrame:
    return (orders.select("order_date").distinct()
                  .select(
                      F.date_format("order_date", "yyyyMMdd").cast("int").alias("date_key"),
                      F.col("order_date").alias("full_date"),
                      F.year("order_date").alias("year"),
                      F.month("order_date").alias("month"),
                      F.date_format("order_date", "MMMM").alias("month_name"),
                      F.quarter("order_date").alias("quarter"),
                      F.date_format("order_date", "EEEE").alias("day_name")))


def fact_sales(orders: DataFrame, products: DataFrame) -> DataFrame:
    # unit_price is today's price list; this project does not track price history.
    return (orders.join(products.select("product_id", "unit_price"), "product_id")
                  .select(
                      "order_id", "customer_id", "product_id",
                      F.date_format("order_date", "yyyyMMdd").cast("int").alias("date_key"),
                      "quantity", "unit_price",
                      (F.col("quantity") * F.col("unit_price")).cast("decimal(12,2)").alias("sales_amount")))
