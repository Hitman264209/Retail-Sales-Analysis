"""
generate_data.py
-----------------
Generates a realistic (synthetic) retail sales dataset for analysis practice.

The data is deliberately messy in the ways real-world business data usually
is: missing values, duplicate rows, inconsistent text casing, and a few
stray negative quantities (representing returns/refunds). This gives the
analysis notebook real cleaning work to do, rather than starting from an
already-perfect CSV.
"""

import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

random.seed(42)
np.random.seed(42)

# ---------- Reference data ----------

CATEGORIES = {
    "Electronics": ["Wireless Earbuds", "Bluetooth Speaker", "Phone Charger", "Laptop Stand", "USB-C Cable"],
    "Clothing": ["Cotton T-Shirt", "Denim Jeans", "Hoodie", "Running Shoes", "Winter Jacket"],
    "Home & Kitchen": ["Non-stick Pan", "Coffee Maker", "Bed Sheets", "Table Lamp", "Storage Boxes"],
    "Beauty": ["Face Moisturizer", "Shampoo", "Lipstick Set", "Sunscreen SPF50", "Hair Dryer"],
    "Sports": ["Yoga Mat", "Dumbbell Set", "Water Bottle", "Cricket Bat", "Football"],
}

REGIONS = ["North", "South", "East", "West"]
PAYMENT_METHODS = ["Credit Card", "UPI", "Debit Card", "Cash on Delivery", "Net Banking"]

# Rough per-item base price ranges (INR) so revenue numbers feel plausible
PRICE_RANGES = {
    "Wireless Earbuds": (1200, 3500), "Bluetooth Speaker": (900, 2800),
    "Phone Charger": (300, 900), "Laptop Stand": (600, 1800), "USB-C Cable": (150, 500),
    "Cotton T-Shirt": (400, 900), "Denim Jeans": (1000, 2200), "Hoodie": (900, 2000),
    "Running Shoes": (1500, 4000), "Winter Jacket": (2000, 5000),
    "Non-stick Pan": (500, 1500), "Coffee Maker": (1500, 4000), "Bed Sheets": (700, 2000),
    "Table Lamp": (400, 1200), "Storage Boxes": (300, 900),
    "Face Moisturizer": (300, 900), "Shampoo": (200, 700), "Lipstick Set": (400, 1200),
    "Sunscreen SPF50": (350, 800), "Hair Dryer": (800, 2200),
    "Yoga Mat": (400, 1200), "Dumbbell Set": (1000, 3000), "Water Bottle": (200, 600),
    "Cricket Bat": (1200, 3500), "Football": (500, 1500),
}

FIRST_NAMES = ["Aarav", "Priya", "Rohan", "Ananya", "Vikram", "Sneha", "Arjun", "Kavya",
               "Rahul", "Isha", "Karan", "Meera", "Aditya", "Divya", "Sanjay", "Pooja"]
LAST_NAMES = ["Sharma", "Patel", "Reddy", "Nair", "Gupta", "Iyer", "Singh", "Rao",
              "Kumar", "Joshi", "Mehta", "Verma"]

N_ROWS = 1500
START_DATE = datetime(2025, 8, 1)
END_DATE = datetime(2026, 7, 31)


def random_date():
    # Weight towards Oct-Dec (festive season) for realism
    if random.random() < 0.15:
        year = random.choice([2025])
        month = random.choice([10, 11, 12])
        day = random.randint(1, 28)
        return datetime(year, month, day)
    delta_days = (END_DATE - START_DATE).days
    return START_DATE + timedelta(days=random.randint(0, delta_days))


def build_rows(n):
    rows = []
    for i in range(n):
        category = random.choice(list(CATEGORIES.keys()))
        product = random.choice(CATEGORIES[category])
        low, high = PRICE_RANGES[product]
        unit_price = round(random.uniform(low, high), 2)
        quantity = random.choice([1, 1, 1, 2, 2, 3, 4])

        # ~2% of rows are refunds -> negative quantity
        if random.random() < 0.02:
            quantity = -quantity

        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        region = random.choice(REGIONS)
        payment = random.choice(PAYMENT_METHODS)
        order_date = random_date()

        # Introduce messiness
        if random.random() < 0.05:
            region = None  # missing region
        if random.random() < 0.08:
            category = category.upper()  # inconsistent casing
        elif random.random() < 0.08:
            category = category.lower()
        if random.random() < 0.03:
            payment = None  # missing payment method

        rows.append({
            "order_id": 100000 + i,
            "order_date": order_date.strftime("%Y-%m-%d"),
            "customer_name": name,
            "category": category,
            "product": product,
            "quantity": quantity,
            "unit_price": unit_price,
            "region": region,
            "payment_method": payment,
        })
    return rows


def main():
    rows = build_rows(N_ROWS)
    df = pd.DataFrame(rows)

    # Duplicate ~2% of rows (real data often has accidental duplicate entries)
    dup_sample = df.sample(frac=0.02, random_state=1)
    df = pd.concat([df, dup_sample], ignore_index=True)

    # Shuffle
    df = df.sample(frac=1, random_state=7).reset_index(drop=True)

    out_path = "/home/claude/retail_sales_analysis/data/retail_sales_raw.csv"
    df.to_csv(out_path, index=False)
    print(f"Wrote {len(df)} rows to {out_path}")
    print(df.head())
    print("\nMissing values per column:")
    print(df.isna().sum())


if __name__ == "__main__":
    main()
