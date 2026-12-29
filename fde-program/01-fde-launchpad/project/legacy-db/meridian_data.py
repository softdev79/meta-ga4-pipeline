"""Deterministic synthetic data for Meridian Retail.

Every person, phone number and email here is invented. Emails use example.com
(reserved for documentation) and phone numbers start with 00000, which is not a
real Indian mobile range, so no real person can ever be contacted by accident.

The same seed always gives the same data. That matters: every learner gets the
same answers, and tests can compare your pipeline against the known truth.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import datetime, timedelta

SEED = 20261127
END = datetime(2026, 11, 20, 23, 0, 0)  # one week before Black Friday 2026
DAYS = 90

FIRST = """Aarav Aditi Ananya Arjun Asha Bhavna Chetan Deepa Dev Divya Farhan Gauri Harsh Imran Isha Jaya
Kabir Karan Kavya Lakshmi Leela Manish Meera Mohan Nadia Neha Nikhil Nisha Omkar Pallavi Pooja Prakash Rahul Ravi
Rekha Ritu Rohan Sana Sanjay Shreya Simran Sunil Tara Uma Varun Vidya Vikram Yash Zara Zoya""".split()
LAST = """Agarwal Ahmed Banerjee Bhat Chopra Das Desai Dutta Fernandes Ghosh Gupta Iyer Jain Joshi Kapoor Khan
Kulkarni Kumar Malhotra Mehta Menon Mishra Nair Pandey Patel Pillai Rao Reddy Saxena Shah Sharma Shetty Singh
Sinha Thomas Verma Yadav""".split()
CITIES = [("Pune", "411001"), ("Mumbai", "400001"), ("Bengaluru", "560001"), ("Delhi", "110001"),
          ("Hyderabad", "500001"), ("Chennai", "600001"), ("Kolkata", "700001"), ("Ahmedabad", "380001"),
          ("Jaipur", "302001"), ("Kochi", "682001")]
CATEGORIES = {
    "Electronics": (["Bluetooth Speaker", "Power Bank", "Wireless Mouse", "Headphones", "LED Lamp"], 499, 7999),
    "Kitchen": (["Pressure Cooker", "Mixer Jar", "Steel Bottle", "Knife Set", "Non-stick Pan"], 199, 4999),
    "Apparel": (["Cotton Kurta", "Denim Jacket", "Running Shoes", "Formal Shirt", "Wool Scarf"], 299, 3999),
    "Toys": (["Building Blocks", "Puzzle Box", "Remote Car", "Plush Bear", "Board Game"], 149, 2499),
    "Home": (["Bedsheet Set", "Wall Clock", "Curtain Pair", "Storage Basket", "Floor Mat"], 199, 3499),
}
WAREHOUSES = [("BLR", "Bengaluru Fulfilment Centre", "Bengaluru"),
              ("BHI", "Bhiwandi Fulfilment Centre", "Bhiwandi"),
              ("GGN", "Gurugram Fulfilment Centre", "Gurugram")]
STATUSES = ["placed", "paid", "picking", "packed", "shipped", "delivered", "cancelled", "returned"]
PAYMENTS = ["upi", "card", "cod", "netbanking"]


@dataclass
class Dataset:
    customers: list[dict] = field(default_factory=list)
    products: list[dict] = field(default_factory=list)
    warehouses: list[dict] = field(default_factory=list)
    orders: list[dict] = field(default_factory=list)
    order_items: list[dict] = field(default_factory=list)
    inventory: list[dict] = field(default_factory=list)


def _status_for_age(rng: random.Random, age_days: float) -> str:
    """Older orders are further along their life. A 60-day-old order is not still 'picking'."""
    if age_days < 1:
        return rng.choice(["placed", "paid", "paid", "picking", "cancelled"])
    if age_days < 3:
        return rng.choices(["paid", "picking", "packed", "shipped", "cancelled"], [2, 3, 3, 3, 1])[0]
    if age_days < 7:
        return rng.choices(["packed", "shipped", "delivered", "cancelled"], [1, 5, 6, 1])[0]
    return rng.choices(["delivered", "returned", "cancelled", "shipped"], [88, 5, 6, 1])[0]


def generate(customers: int = 2000, products: int = 300, orders: int = 12000, seed: int = SEED) -> Dataset:
    rng = random.Random(seed)
    data = Dataset()

    for i in range(1, customers + 1):
        first, last = rng.choice(FIRST), rng.choice(LAST)
        city, pin = rng.choice(CITIES)
        data.customers.append({
            "customer_id": i,
            "full_name": f"{first} {last}",
            "email": f"{first}.{last}{i}@example.com".lower(),
            "phone": f"+9100000{i:05d}",
            "city": city,
            "pincode": pin,
            "date_of_birth": f"{rng.randint(1955, 2007)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
            "created_at": END - timedelta(days=rng.randint(90, 1800), minutes=rng.randint(0, 1439)),
            "status": "inactive" if rng.random() < 0.06 else "active",
        })

    for i in range(1, products + 1):
        category = rng.choice(list(CATEGORIES))
        names, low, high = CATEGORIES[category]
        rupees = rng.randint(low, high)
        data.products.append({
            "product_id": i,
            "sku": f"MR-{category[:3].upper()}-{i:04d}",
            "name": f"{rng.choice(names)} {rng.choice(['Classic', 'Pro', 'Lite', 'Max', 'Mini', 'Plus'])}",
            "category": category,
            "unit_price_paise": rupees * 100 - rng.choice([0, 1]),  # 499.00 or 498.99
            "is_active": rng.random() > 0.05,
        })

    for i, (code, name, city) in enumerate(WAREHOUSES, start=1):
        data.warehouses.append({"warehouse_id": i, "code": code, "name": name, "city": city})

    # A few products and customers are far more popular than the rest - real demand is never even.
    product_weight = [1 / (rank ** 0.7) for rank in range(1, products + 1)]
    rng.shuffle(product_weight)
    customer_weight = [1 / (rank ** 0.5) for rank in range(1, customers + 1)]
    rng.shuffle(customer_weight)

    ordered_times = sorted(END - timedelta(days=rng.random() * DAYS) for _ in range(orders))
    buyers = rng.choices(data.customers, customer_weight, k=orders)
    for order_id, (ordered_at, buyer) in enumerate(zip(ordered_times, buyers), start=100001):
        ordered_at = ordered_at.replace(microsecond=0)
        age = (END - ordered_at).total_seconds() / 86400
        status = _status_for_age(rng, age)
        chosen = {p["product_id"]: p for p in
                  rng.choices(data.products, product_weight, k=rng.choices([1, 2, 3, 4, 5], [38, 28, 18, 10, 6])[0])}
        total = 0
        for line_no, product in enumerate(chosen.values(), start=1):
            qty = rng.choices([1, 2, 3, 4], [70, 20, 7, 3])[0]
            discount = rng.choices([0, 5, 10, 20], [60, 18, 15, 7])[0]
            line = round(product["unit_price_paise"] * qty * (100 - discount) / 100)
            total += line
            data.order_items.append({
                "order_id": order_id, "line_no": line_no, "product_id": product["product_id"], "quantity": qty,
                "unit_price_paise": product["unit_price_paise"], "discount_pct": discount,
            })
        moved = min(END, ordered_at + timedelta(hours=rng.random() * min(age * 24, 120)))
        data.orders.append({
            "order_id": order_id, "customer_id": buyer["customer_id"], "warehouse_id": rng.randint(1, 3),
            "status": status, "payment_method": rng.choices(PAYMENTS, [55, 20, 17, 8])[0],
            "ordered_at": ordered_at, "total_paise": total, "updated_at": moved.replace(microsecond=0),
        })

    for warehouse in data.warehouses:
        for product in data.products:
            on_hand = 0 if rng.random() < 0.04 else rng.randint(1, 400)
            data.inventory.append({
                "warehouse_id": warehouse["warehouse_id"], "product_id": product["product_id"],
                "on_hand": on_hand, "reserved": min(on_hand, rng.randint(0, 12)), "updated_at": END,
            })
    return data


if __name__ == "__main__":
    d = generate()
    print(f"customers={len(d.customers)} products={len(d.products)} orders={len(d.orders)} "
          f"order_items={len(d.order_items)} inventory={len(d.inventory)}")
