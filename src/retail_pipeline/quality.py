"""Checks that must pass before gold data is used."""
from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def check_unique(df: DataFrame, column: str) -> bool:
    return df.groupBy(column).count().where(F.col("count") > 1).limit(1).count() == 0


def check_foreign_key(fact: DataFrame, dim: DataFrame, key: str) -> bool:
    return fact.join(dim, key, "left_anti").limit(1).count() == 0


def run_checks(fact: DataFrame, customers: DataFrame, products: DataFrame, dates: DataFrame) -> None:
    results = {
        "order_id is unique": check_unique(fact, "order_id"),
        "customer keys match": check_foreign_key(fact, customers, "customer_id"),
        "product keys match": check_foreign_key(fact, products, "product_id"),
        "date keys match": check_foreign_key(fact, dates, "date_key"),
        "sales are positive": fact.where(F.col("sales_amount") <= 0).limit(1).count() == 0,
    }
    for name, passed in results.items():
        print(f"[{'PASS' if passed else 'FAIL'}] {name}")
    failed = [name for name, passed in results.items() if not passed]
    if failed:
        raise ValueError(f"Data quality checks failed: {failed}")
