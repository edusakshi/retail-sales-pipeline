"""Creates synthetic retail data with deliberate errors for the cleaning step."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
CITIES = ["Mumbai", "Delhi", "Pune", "Bengaluru", "Dehradun", "Jaipur"]
PRODUCTS = {
    "Personal Care": [("Shampoo", 250), ("Soap", 45), ("Toothpaste", 90), ("Face Wash", 180)],
    "Home Care": [("Detergent", 320), ("Dish Liquid", 110), ("Floor Cleaner", 150)],
    "Baby Care": [("Diapers", 699), ("Baby Wipes", 199)],
}


def write(name, header, rows):
    with open(RAW / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    RAW.mkdir(parents=True, exist_ok=True)

    customers = []
    for i in range(1, 201):
        city = random.choice(CITIES)
        # messy casing and spaces, fixed later in silver
        messy = random.choice([city, city, city, city.upper(), f"  {city.lower()} "])
        customers.append([f"C{i:04d}", f"Customer {i}", messy])
    write("customers.csv", ["customer_id", "customer_name", "city"], customers)

    products = []
    for category, items in PRODUCTS.items():
        for name, price in items:
            products.append([f"P{len(products) + 1:03d}", name, category, price])
    write("products.csv", ["product_id", "product_name", "category", "unit_price"], products)

    orders = []
    for i in range(1, 5001):
        order_date = date(2025, 1, 1) + timedelta(days=random.randrange(365))
        row = [f"O{i:06d}", f"C{random.randint(1, 200):04d}",
               f"P{random.randint(1, len(products)):03d}",
               random.randint(1, 6), order_date.isoformat()]
        roll = random.random()
        if roll < 0.01:
            row[1] = ""                      # missing customer
        elif roll < 0.02:
            row[3] = -row[3]                 # negative quantity
        elif roll < 0.03:
            row[4] = "not-a-date"            # bad date
        elif roll < 0.04:
            row[2] = "P999"                  # unknown product
        orders.append(row)
    orders += random.sample(orders, 75)      # duplicate rows
    write("orders.csv", ["order_id", "customer_id", "product_id", "quantity", "order_date"], orders)


if __name__ == "__main__":
    main()
