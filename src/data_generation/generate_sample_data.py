"""
E-commerce sample data generator (Bronze layer source data).

Generates three related CSV files into ../../data/:
    - products.csv   (500 rows)
    - customers.csv  (10,000 rows, + 10 duplicate ids)
    - orders.csv     (100,000 rows, + 20 duplicate ids)

Intentional data-quality issues are injected so that a Silver-layer
cleansing job has realistic problems to detect:

customers.csv
    * 50 rows with NULL email                 (completeness)
    * 10 duplicate customer_id rows           (uniqueness)

orders.csv
    * 100 rows with NULL customer_id          (completeness)
    * 200 rows with NULL product_id           (completeness)
    * 50 rows with customer_id not in customers (referential integrity)
    * 30 rows with product_id not in products   (referential integrity)
    * 20 duplicate order_id rows              (uniqueness)

Only the Python standard library is used, so the script runs anywhere.
"""

from __future__ import annotations

import csv
import os
import random
from datetime import date, timedelta

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
SEED = 42

NUM_PRODUCTS = 500
NUM_CUSTOMERS = 10_000
NUM_ORDERS = 100_000

# customers issues
NULL_EMAIL_ROWS = 50
DUPLICATE_CUSTOMER_ROWS = 10

# orders issues
NULL_CUSTOMER_ID_ROWS = 100
NULL_PRODUCT_ID_ROWS = 200
ORPHAN_CUSTOMER_ROWS = 50   # customer_id not present in customers
ORPHAN_PRODUCT_ROWS = 30    # product_id not present in products
DUPLICATE_ORDER_ROWS = 20

# Write the CSVs into the project-level ../../data/ folder.
OUTPUT_DIR = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
)

random.seed(SEED)

# --------------------------------------------------------------------------- #
# Reference vocabulary
# --------------------------------------------------------------------------- #
FIRST_NAMES = [
    "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael",
    "Linda", "William", "Elizabeth", "David", "Barbara", "Richard", "Susan",
    "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen", "Aarav",
    "Aditi", "Rohan", "Priya", "Vikram", "Neha", "Arjun", "Ananya", "Kabir",
    "Isha", "Wei", "Mei", "Chen", "Yan", "Hiroshi", "Yuki", "Sofia", "Lucas",
    "Emma", "Liam", "Olivia", "Noah", "Ava", "Mateo", "Camila", "Diego",
    "Valentina", "Omar", "Fatima", "Youssef",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
    "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
    "Wilson", "Anderson", "Sharma", "Patel", "Gupta", "Singh", "Kumar",
    "Reddy", "Nair", "Wang", "Li", "Zhang", "Liu", "Chen", "Tanaka", "Suzuki",
    "Sato", "Silva", "Santos", "Oliveira", "Souza", "Costa", "Khan", "Ali",
    "Hassan", "Ahmed", "Ibrahim",
]

COUNTRIES = [
    "United States", "United Kingdom", "Canada", "Germany", "France",
    "Australia", "India", "Japan", "Brazil", "Mexico", "Spain", "Italy",
    "Netherlands", "Singapore", "United Arab Emirates",
]

CUSTOMER_SEGMENTS = ["Premium", "Standard", "Basic"]
SEGMENT_WEIGHTS = [0.15, 0.55, 0.30]

EMAIL_DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
                 "icloud.com", "proton.me"]

# category -> list of product base names
CATEGORY_PRODUCTS = {
    "Electronics": ["Wireless Headphones", "Bluetooth Speaker", "Smartphone",
                    "Laptop", "Tablet", "Smartwatch", "USB-C Cable",
                    "Power Bank", "Webcam", "Gaming Mouse"],
    "Home & Kitchen": ["Coffee Maker", "Blender", "Air Fryer", "Toaster",
                       "Vacuum Cleaner", "Cookware Set", "Knife Set",
                       "Dinnerware Set", "Water Bottle", "Storage Box"],
    "Clothing": ["Cotton T-Shirt", "Denim Jeans", "Hoodie", "Running Shoes",
                 "Winter Jacket", "Baseball Cap", "Wool Socks", "Leather Belt",
                 "Rain Coat", "Sneakers"],
    "Books": ["Data Engineering Guide", "Python Cookbook", "Mystery Novel",
              "Science Fiction Anthology", "History of the World",
              "Children's Picture Book", "Self-Help Journal", "Cookbook",
              "Poetry Collection", "Biography"],
    "Sports & Outdoors": ["Yoga Mat", "Dumbbell Set", "Tent", "Sleeping Bag",
                          "Bicycle Helmet", "Football", "Tennis Racket",
                          "Camping Stove", "Hiking Backpack", "Jump Rope"],
    "Beauty": ["Face Cream", "Shampoo", "Lipstick", "Perfume", "Sunscreen",
               "Hair Dryer", "Makeup Kit", "Body Lotion", "Nail Polish",
               "Beard Trimmer"],
    "Toys": ["Building Blocks", "Puzzle Set", "Action Figure", "Board Game",
             "Remote Control Car", "Stuffed Animal", "Doll House",
             "Art Supplies", "Toy Train", "Educational Tablet"],
}

DATE_START = date(2022, 1, 1)
DATE_END = date(2024, 12, 31)


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def random_date(start: date, end: date) -> date:
    """Return a random date between start and end (inclusive)."""
    delta_days = (end - start).days
    return start + timedelta(days=random.randint(0, delta_days))


def money(value: float) -> str:
    """Format a float as a 2-decimal string."""
    return f"{value:.2f}"


# --------------------------------------------------------------------------- #
# products.csv
# --------------------------------------------------------------------------- #
def generate_products() -> list[dict]:
    """Generate the product master table (clean reference data)."""
    products = []
    categories = list(CATEGORY_PRODUCTS.keys())

    for product_id in range(1, NUM_PRODUCTS + 1):
        category = random.choice(categories)
        base_name = random.choice(CATEGORY_PRODUCTS[category])
        variant = random.choice(["Pro", "Lite", "Plus", "Max", "Mini",
                                 "Classic", "2024", "XL", "Eco", ""])
        product_name = f"{base_name} {variant}".strip()

        cost = round(random.uniform(2.0, 800.0), 2)
        price = round(cost * random.uniform(1.15, 1.90), 2)

        stock_quantity = random.randint(0, 5_000)
        reorder_level = random.randint(20, 500)

        products.append({
            "product_id": product_id,
            "product_name": product_name,
            "category": category,
            "price": money(price),
            "cost": money(cost),
            "stock_quantity": stock_quantity,
            "reorder_level": reorder_level,
        })
    return products


# --------------------------------------------------------------------------- #
# customers.csv
# --------------------------------------------------------------------------- #
def generate_customers() -> tuple[list[dict], list[int]]:
    """
    Generate the customer table.

    Returns the list of customer rows (including injected issues) and the
    list of *valid* customer ids (used later as foreign keys in orders).
    """
    customers = []
    valid_customer_ids = list(range(1, NUM_CUSTOMERS + 1))

    for customer_id in valid_customer_ids:
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        name = f"{first} {last}"

        email = (f"{first.lower()}.{last.lower()}{random.randint(1, 9999)}"
                 f"@{random.choice(EMAIL_DOMAINS)}")

        signup = random_date(DATE_START, DATE_END)
        segment = random.choices(CUSTOMER_SEGMENTS, weights=SEGMENT_WEIGHTS)[0]

        if segment == "Premium":
            ltv = random.uniform(2_000, 25_000)
        elif segment == "Standard":
            ltv = random.uniform(300, 3_000)
        else:  # Basic
            ltv = random.uniform(0, 500)

        customers.append({
            "customer_id": customer_id,
            "customer_name": name,
            "email": email,
            "country": random.choice(COUNTRIES),
            "signup_date": signup.isoformat(),
            "customer_segment": segment,
            "lifetime_value": money(ltv),
        })

    # ---- Issue 1: NULL email (completeness) ---------------------------------
    null_email_targets = random.sample(range(len(customers)), NULL_EMAIL_ROWS)
    for idx in null_email_targets:
        customers[idx]["email"] = ""

    # ---- Issue 2: duplicate customer_id (uniqueness) ------------------------
    dup_sources = random.sample(customers[:NUM_CUSTOMERS], DUPLICATE_CUSTOMER_ROWS)
    for src in dup_sources:
        dup = dict(src)
        dup["lifetime_value"] = money(float(src["lifetime_value"]) +
                                      random.uniform(1, 50))
        customers.append(dup)

    random.shuffle(customers)
    return customers, valid_customer_ids


# --------------------------------------------------------------------------- #
# orders.csv
# --------------------------------------------------------------------------- #
def generate_orders(valid_customer_ids: list[int],
                    products: list[dict]) -> list[dict]:
    """Generate the orders fact table with injected quality issues."""
    orders = []
    product_price = {p["product_id"]: float(p["price"]) for p in products}
    valid_product_ids = list(product_price.keys())

    order_statuses = ["Completed", "Pending", "Cancelled"]
    status_weights = [0.70, 0.20, 0.10]

    for order_id in range(1, NUM_ORDERS + 1):
        customer_id = random.choice(valid_customer_ids)
        product_id = random.choice(valid_product_ids)

        quantity = random.randint(1, 10)
        unit_price = product_price[product_id]
        total = round(unit_price * quantity, 2)

        order_dt = random_date(DATE_START, DATE_END)
        status = random.choices(order_statuses, weights=status_weights)[0]

        if status == "Completed":
            payment_dt = order_dt + timedelta(days=random.randint(0, 7))
            payment_date = payment_dt.isoformat()
        else:
            payment_date = ""  # NULL / not yet paid

        orders.append({
            "order_id": order_id,
            "customer_id": customer_id,
            "order_date": order_dt.isoformat(),
            "product_id": product_id,
            "quantity": quantity,
            "unit_price": money(unit_price),
            "total_amount": money(total),
            "order_status": status,
            "payment_date": payment_date,
        })

    # ------------------------------------------------------------------ #
    # Inject issues on distinct, non-overlapping rows.
    # ------------------------------------------------------------------ #
    total_issue_rows = (NULL_CUSTOMER_ID_ROWS + NULL_PRODUCT_ID_ROWS +
                        ORPHAN_CUSTOMER_ROWS + ORPHAN_PRODUCT_ROWS)
    issue_indices = random.sample(range(NUM_ORDERS), total_issue_rows)

    cursor = 0

    # ---- Issue 3: NULL customer_id (completeness) ---------------------------
    for idx in issue_indices[cursor:cursor + NULL_CUSTOMER_ID_ROWS]:
        orders[idx]["customer_id"] = ""
    cursor += NULL_CUSTOMER_ID_ROWS

    # ---- Issue 4: NULL product_id (completeness) ----------------------------
    for idx in issue_indices[cursor:cursor + NULL_PRODUCT_ID_ROWS]:
        orders[idx]["product_id"] = ""
    cursor += NULL_PRODUCT_ID_ROWS

    # ---- Issue 5: orphan customer_id (referential integrity) ----------------
    for idx in issue_indices[cursor:cursor + ORPHAN_CUSTOMER_ROWS]:
        orders[idx]["customer_id"] = random.randint(900_001, 999_999)
    cursor += ORPHAN_CUSTOMER_ROWS

    # ---- Issue 6: orphan product_id (referential integrity) -----------------
    for idx in issue_indices[cursor:cursor + ORPHAN_PRODUCT_ROWS]:
        orders[idx]["product_id"] = random.randint(9_001, 9_999)
    cursor += ORPHAN_PRODUCT_ROWS

    # ---- Issue 7: duplicate order_id (uniqueness) ---------------------------
    dup_sources = random.sample(orders[:NUM_ORDERS], DUPLICATE_ORDER_ROWS)
    for src in dup_sources:
        orders.append(dict(src))

    random.shuffle(orders)
    return orders


# --------------------------------------------------------------------------- #
# Writers
# --------------------------------------------------------------------------- #
def write_csv(filename: str, rows: list[dict], fieldnames: list[str]) -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    size_kb = os.path.getsize(path) / 1024
    print(f"  wrote {filename:15s} {len(rows):>7,} rows  ({size_kb:,.1f} KB)")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> None:
    print("Generating e-commerce sample data...\n")

    products = generate_products()
    customers, valid_customer_ids = generate_customers()
    orders = generate_orders(valid_customer_ids, products)

    write_csv("products.csv", products, [
        "product_id", "product_name", "category", "price", "cost",
        "stock_quantity", "reorder_level",
    ])
    write_csv("customers.csv", customers, [
        "customer_id", "customer_name", "email", "country", "signup_date",
        "customer_segment", "lifetime_value",
    ])
    write_csv("orders.csv", orders, [
        "order_id", "customer_id", "order_date", "product_id", "quantity",
        "unit_price", "total_amount", "order_status", "payment_date",
    ])

    print("\nInjected data-quality issues:")
    print(f"  customers: {NULL_EMAIL_ROWS} NULL email, "
          f"{DUPLICATE_CUSTOMER_ROWS} duplicate customer_id")
    print(f"  orders   : {NULL_CUSTOMER_ID_ROWS} NULL customer_id, "
          f"{NULL_PRODUCT_ID_ROWS} NULL product_id, "
          f"{ORPHAN_CUSTOMER_ROWS} orphan customer_id, "
          f"{ORPHAN_PRODUCT_ROWS} orphan product_id, "
          f"{DUPLICATE_ORDER_ROWS} duplicate order_id")
    print("\nDone.")


if __name__ == "__main__":
    main()
