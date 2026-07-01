"""A realistic, deterministic sample sales dataset so the demo works with one click."""

import datetime as dt
import random

REGIONS = ["North", "South", "East", "West", "Central"]
REGION_WEIGHTS = [0.26, 0.18, 0.22, 0.20, 0.14]
CHANNELS = ["Online", "Retail", "Partner", "Wholesale"]
CHANNEL_WEIGHTS = [0.42, 0.30, 0.16, 0.12]

CATALOG = {
    "Electronics": [("Wireless Earbuds", 39, 129), ("Smart Watch", 89, 299), ("Bluetooth Speaker", 29, 149)],
    "Home & Kitchen": [("Air Fryer", 59, 179), ("Coffee Maker", 35, 149), ("Vacuum Cleaner", 79, 349)],
    "Apparel": [("Running Shoes", 45, 140), ("Winter Jacket", 60, 220), ("Backpack", 25, 95)],
    "Beauty": [("Skincare Set", 20, 89), ("Hair Dryer", 30, 120), ("Perfume", 40, 160)],
    "Sports": [("Yoga Mat", 15, 55), ("Dumbbell Set", 40, 180), ("Bicycle Helmet", 25, 90)],
}

# Gentle seasonal lift so the monthly trend chart tells a story (index by calendar month).
MONTH_LIFT = [0.82, 0.85, 0.95, 1.0, 1.05, 1.02, 0.98, 1.0, 1.08, 1.12, 1.28, 1.35]


def generate(n: int = 1400, seed: int = 42, anchor: dt.date = dt.date(2026, 6, 30)) -> list[dict]:
    rng = random.Random(seed)
    categories = list(CATALOG.keys())
    rows = []
    for _ in range(n):
        day = anchor - dt.timedelta(days=rng.randint(0, 364))
        category = rng.choice(categories)
        product, low, high = rng.choice(CATALOG[category])
        region = rng.choices(REGIONS, weights=REGION_WEIGHTS)[0]
        channel = rng.choices(CHANNELS, weights=CHANNEL_WEIGHTS)[0]
        quantity = rng.randint(1, 6)
        unit_price = round(rng.uniform(low, high), 2)
        lift = MONTH_LIFT[day.month - 1]
        amount = round(quantity * unit_price * lift, 2)
        customer = f"CUST-{1000 + rng.randint(0, 249)}"
        rows.append(
            {
                "date": day.isoformat(),
                "region": region,
                "category": category,
                "product": product,
                "channel": channel,
                "customer": customer,
                "quantity": quantity,
                "unit_price": unit_price,
                "amount": amount,
            }
        )
    rows.sort(key=lambda r: r["date"])
    return rows
