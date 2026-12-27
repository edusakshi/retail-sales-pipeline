"""Runs the whole pipeline on your computer (needs Java 17 and Python)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from pyspark.sql import SparkSession  # noqa: E402

from retail_pipeline import bronze, gold, quality, silver  # noqa: E402


def main():
    spark = (SparkSession.builder.master("local[2]").appName("retail")
             .config("spark.sql.shuffle.partitions", "4")
             .config("spark.sql.ansi.enabled", "true")  # same strictness as Databricks serverless
             .getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    out = ROOT / "output"

    def save(df, layer, name):
        path = str(out / layer / name)
        df.write.mode("overwrite").parquet(path)
        return spark.read.parquet(path)

    raw = {}
    for name in ("customers", "products", "orders"):
        df = bronze.read_raw(spark, str(ROOT / "data" / "raw" / f"{name}.csv"))
        raw[name] = save(bronze.add_metadata(df, f"{name}.csv"), "bronze", name)

    customers = save(silver.clean_customers(raw["customers"]), "silver", "customers")
    products = save(silver.clean_products(raw["products"]), "silver", "products")
    valid, rejected = silver.clean_orders(raw["orders"], customers, products)
    orders = save(valid, "silver", "orders")
    rejected = save(rejected, "silver", "rejected_orders")

    dates = save(gold.dim_date(orders), "gold", "dim_date")
    fact = save(gold.fact_sales(orders, products), "gold", "fact_sales")
    customers = save(customers, "gold", "dim_customer")
    products = save(products, "gold", "dim_product")
    quality.run_checks(fact, customers, products, dates)

    print(f"raw rows={raw['orders'].count()} valid={orders.count()} rejected={rejected.count()}")
    rejected.groupBy("reject_reason").count().show()

    for name, df in [("fact_sales", fact), ("dim_date", dates),
                     ("dim_customer", customers), ("dim_product", products)]:
        df.createOrReplaceTempView(name)
        (out / "dashboard").mkdir(parents=True, exist_ok=True)
        df.toPandas().to_csv(out / "dashboard" / f"{name}.csv", index=False)

    sql = (ROOT / "sql" / "analysis_queries.sql").read_text()
    for number, statement in enumerate([s for s in sql.split(";") if s.strip()], 1):
        print(f"--- Query {number} ---")
        spark.sql(statement).show(5, truncate=False)
    spark.stop()


if __name__ == "__main__":
    main()
