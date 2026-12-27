from retail_pipeline import silver


def make_dims(spark):
    customers = spark.createDataFrame([("C1", "A", "  mumbai ")], ["customer_id", "customer_name", "city"])
    products = spark.createDataFrame([("P1", "Soap", "Personal Care", "45")],
                                     ["product_id", "product_name", "category", "unit_price"])
    return silver.clean_customers(customers), silver.clean_products(products)


def make_orders(spark, rows):
    return spark.createDataFrame(rows, "order_id string, customer_id string, product_id string, "
                                       "quantity string, order_date string")


def test_city_is_trimmed_and_capitalised(spark):
    customers, _ = make_dims(spark)
    assert customers.first()["city"] == "Mumbai"


def test_duplicates_are_removed(spark):
    customers, products = make_dims(spark)
    row = ("O1", "C1", "P1", "2", "2025-01-05")
    valid, rejected = silver.clean_orders(make_orders(spark, [row, row]), customers, products)
    assert valid.count() == 1
    assert rejected.count() == 0


def test_bad_rows_get_a_reason(spark):
    customers, products = make_dims(spark)
    rows = [("O1", None, "P1", "1", "2025-01-05"),
            ("O2", "C1", "P9", "1", "2025-01-05"),
            ("O3", "C1", "P1", "-2", "2025-01-05"),
            ("O4", "C1", "P1", "abc", "2025-01-05"),
            ("O5", "C1", "P1", "1", "not-a-date")]
    valid, rejected = silver.clean_orders(make_orders(spark, rows), customers, products)
    reasons = {r["order_id"]: r["reject_reason"] for r in rejected.collect()}
    assert valid.count() == 0
    assert reasons == {"O1": "unknown_customer", "O2": "unknown_product", "O3": "invalid_quantity",
                       "O4": "invalid_quantity", "O5": "invalid_date"}
