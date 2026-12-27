"""Silver layer: clean, type and validate. Bad rows are kept with a reason."""
from typing import Tuple

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

ORDER_COLUMNS = ["order_id", "customer_id", "product_id", "quantity", "order_date"]


def clean_customers(df: DataFrame) -> DataFrame:
    return (df.select(
                F.trim("customer_id").alias("customer_id"),
                F.trim("customer_name").alias("customer_name"),
                F.initcap(F.trim("city")).alias("city"))
              .where(F.col("customer_id") != "")
              .dropDuplicates(["customer_id"]))


def clean_products(df: DataFrame) -> DataFrame:
    return (df.select(
                F.trim("product_id").alias("product_id"),
                F.trim("product_name").alias("product_name"),
                F.trim("category").alias("category"),
                F.expr("try_cast(unit_price as decimal(10,2))").alias("unit_price"))
              .where((F.col("product_id") != "") & (F.col("unit_price") > 0))
              .dropDuplicates(["product_id"]))


def clean_orders(df: DataFrame, customers: DataFrame, products: DataFrame) -> Tuple[DataFrame, DataFrame]:
    """Returns (valid_orders, rejected_orders)."""
    typed = (df.select(*ORDER_COLUMNS)
               .dropDuplicates()
               .withColumn("qty", F.expr("try_cast(quantity as int)"))
               .withColumn("dt", F.expr("cast(try_to_timestamp(order_date, 'yyyy-MM-dd') as date)")))

    known_customers = customers.select("customer_id").withColumn("has_customer", F.lit(True))
    known_products = products.select("product_id").withColumn("has_product", F.lit(True))
    joined = (typed.join(known_customers, "customer_id", "left")
                   .join(known_products, "product_id", "left"))

    reason = (F.when(F.col("order_id").isNull(), "missing_order_id")
               .when(F.col("has_customer").isNull(), "unknown_customer")
               .when(F.col("has_product").isNull(), "unknown_product")
               .when(F.col("qty").isNull() | (F.col("qty") <= 0), "invalid_quantity")
               .when(F.col("dt").isNull(), "invalid_date"))
    checked = joined.withColumn("reject_reason", reason)

    valid = (checked.where(F.col("reject_reason").isNull())
                    .select("order_id", "customer_id", "product_id",
                            F.col("qty").alias("quantity"), F.col("dt").alias("order_date")))
    rejected = checked.where(F.col("reject_reason").isNotNull()).select(*ORDER_COLUMNS, "reject_reason")
    return valid, rejected
