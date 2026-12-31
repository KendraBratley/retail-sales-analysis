"""Generate a synthetic (made-up) retail sales dataset for practice.

The data is intentionally a little messy -- duplicate rows, missing values,
inconsistent text, and a few impossible numbers -- so the cleaning step has
real work to do, just like with real-world data.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)  # same "random" data every run, so results are reproducible

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "sales_raw.csv"

REGIONS = ["North", "South", "East", "West"]
CHANNELS = ["Online", "In-Store"]
PRODUCTS = {
    # product: (category, unit price)
    "Wireless Mouse": ("Electronics", 24.99),
    "USB-C Charger": ("Electronics", 19.99),
    "Bluetooth Speaker": ("Electronics", 59.99),
    "Desk Lamp": ("Home", 34.99),
    "Throw Blanket": ("Home", 29.99),
    "Coffee Mug Set": ("Home", 22.50),
    "Yoga Mat": ("Sports", 27.99),
    "Water Bottle": ("Sports", 14.99),
    "Running Socks": ("Sports", 9.99),
    "Notebook 3-Pack": ("Office", 11.99),
    "Gel Pens 10-Pack": ("Office", 8.49),
    "Desk Organizer": ("Office", 18.99),
}

# Some months sell more than others (holiday bump in Nov/Dec).
MONTH_WEIGHT = {1: 0.8, 2: 0.75, 3: 0.9, 4: 0.9, 5: 1.0, 6: 1.0,
                7: 1.05, 8: 1.1, 9: 0.95, 10: 1.0, 11: 1.4, 12: 1.7}


def main() -> None:
    rows = []
    start = date(2025, 1, 1)
    order_id = 10000
    for day in range(365):
        d = start + timedelta(days=day)
        n_orders = int(random.gauss(14, 3) * MONTH_WEIGHT[d.month])
        for _ in range(max(n_orders, 1)):
            order_id += 1
            product = random.choice(list(PRODUCTS))
            category, price = PRODUCTS[product]
            channel = random.choices(CHANNELS, weights=[0.58, 0.42])[0]
            qty = random.choices([1, 2, 3, 4, 5], weights=[50, 25, 12, 8, 5])[0]
            discount = random.choices([0, 0.1, 0.2], weights=[70, 20, 10])[0]
            rows.append({
                "order_id": order_id,
                "order_date": d.isoformat(),
                "region": random.choice(REGIONS),
                "channel": channel,
                "product": product,
                "category": category,
                "unit_price": price,
                "quantity": qty,
                "discount": discount,
                "customer_id": f"C{random.randint(1, 900):04d}",
            })

    # --- Add realistic mess ---
    for r in random.sample(rows, 40):          # inconsistent text
        r["region"] = random.choice([r["region"].lower(), r["region"].upper() + " "])
    for r in random.sample(rows, 25):          # missing values
        r[random.choice(["region", "quantity"])] = ""
    for r in random.sample(rows, 8):           # impossible quantities
        r["quantity"] = random.choice([0, -1, -3])
    rows += random.sample(rows, 30)            # duplicate rows
    random.shuffle(rows)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows):,} rows to {OUT.relative_to(OUT.parents[2])}")


if __name__ == "__main__":
    main()
