from datetime import date
from decimal import Decimal

import pytest

from retail_pipeline import gold, quality


def test_sales_amount_and_date_key(spark):
    orders = spark.createDataFrame([("O1", "C1", "P1", 3, date(2025, 1, 5))],
                                   "order_id string, customer_id string, product_id string, "
                                   "quantity int, order_date date")
    products = spark.createDataFrame([("P1", Decimal("45.00"))], "product_id string, unit_price decimal(10,2)")
    row = gold.fact_sales(orders, products).first()
    assert row["sales_amount"] == Decimal("135.00")
    assert row["date_key"] == 20250105
    assert gold.dim_date(orders).first()["day_name"] == "Sunday"


def test_duplicate_order_fails_checks(spark):
    fact = spark.createDataFrame([("O1", "C1", "P1", 1, 10.0)] * 2,
                                 "order_id string, customer_id string, product_id string, "
                                 "date_key int, sales_amount double")
    customers = spark.createDataFrame([("C1",)], ["customer_id"])
    products = spark.createDataFrame([("P1",)], ["product_id"])
    dates = spark.createDataFrame([(1,)], "date_key int")
    with pytest.raises(ValueError):
        quality.run_checks(fact, customers, products, dates)
