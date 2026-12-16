
import random
from pathlib import Path
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pandas as pd
from faker import Faker

fake = Faker("en_IN")
Faker.seed(42)
random.seed(42)

BASE_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"

for folder in [
    "customers", "products", "orders",
    "tickets", "resolutions"
]:
    (BASE_DIR / folder).mkdir(parents=True, exist_ok=True)

# -------------------------
# 1. CUSTOMERS
# -------------------------

customers = []

for customer_id in range(1, 21):
    customers.append({
        "id": customer_id,
        "name": fake.name(),
        "email": f"customer{customer_id}@example.com",
        "phone": fake.phone_number(),
        "created_at": fake.date_time_between(
            start_date="-2y", end_date="now"
        )
    })

# -------------------------
# 2. PRODUCTS
# -------------------------

product_names = [
    "Wireless Headphones", "Smart Watch", "Bluetooth Speaker",
    "Laptop Stand", "Mechanical Keyboard", "Wireless Mouse",
    "USB-C Hub", "Power Bank", "Webcam", "Monitor",
    "Phone Case", "Fast Charger", "Tablet", "Gaming Mouse",
    "Laptop Backpack"
]

products = []

for product_id, name in enumerate(product_names, start=1):
    products.append({
        "id": product_id,
        "sku": f"SHOP-{product_id:04d}",
        "name": name,
        "description": f"ShopSphere {name}",
        "price": Decimal(str(random.randint(500, 15000))),
        "is_active": True
    })

# -------------------------
# 3. ORDERS AND ORDER ITEMS
# -------------------------

orders = []
order_items = []

for order_id in range(1, 31):
    customer_id = random.randint(1, 20)
    order_date = fake.date_time_between(
        start_date="-1y", end_date="now"
    )

    selected_products = random.sample(products, random.randint(1, 3))
    total = Decimal("0.00")

    for item_number, product in enumerate(selected_products, start=1):
        quantity = random.randint(1, 3)
        unit_price = product["price"]
        total += unit_price * quantity

        order_items.append({
            "id": len(order_items) + 1,
            "order_id": order_id,
            "product_id": product["id"],
            "quantity": quantity,
            "unit_price": unit_price
        })

    orders.append({
        "id": order_id,
        "order_number": f"ORD-{order_id:05d}",
        "customer_id": customer_id,
        "status": random.choice([
            "delivered", "shipped", "processing", "cancelled"
        ]),
        "total_amount": total,
        "created_at": order_date
    })

# -------------------------
# 4. SUPPORT TICKETS
# -------------------------

ticket_subjects = {
    "delivery": [
        "Order has not arrived",
        "Delivery is delayed",
        "Package marked delivered but not received"
    ],
    "refund": [
        "Refund not received",
        "Request for order refund",
        "Refund amount is incorrect"
    ],
    "product": [
        "Product arrived damaged",
        "Item is not working",
        "Received the wrong product"
    ],
    "payment": [
        "Payment deducted but order not placed",
        "Duplicate payment",
        "Payment failure"
    ],
    "return": [
        "Request to return an item",
        "Return pickup not scheduled",
        "Return request rejected"
    ]
}

tickets = []

for ticket_id in range(1, 51):
    category = random.choice(list(ticket_subjects.keys()))
    customer_id = random.randint(1, 20)

    tickets.append({
        "id": ticket_id,
        "ticket_number": f"TKT-{ticket_id:05d}",
        "customer_id": customer_id,
        "subject": random.choice(ticket_subjects[category]),
        "description": (
            f"{fake.sentence()} "
            f"{fake.sentence()} "
            f"The customer is requesting assistance."
        ),
        "category": category,
        "priority": random.choice(["low", "medium", "high", "urgent"]),
        "status": "open",
        "created_at": fake.date_time_between(
            start_date="-6m", end_date="now"
        )
    })

# -------------------------
# 5. TICKET RESOLUTIONS
# -------------------------

resolution_templates = {
    "delivery": "Delivery investigation initiated. Tracking details reviewed.",
    "refund": "Refund request reviewed and processed according to policy.",
    "product": "Product issue reviewed. Replacement eligibility checked.",
    "payment": "Payment transaction checked and payment status verified.",
    "return": "Return request reviewed against the return policy."
}

resolutions = []

# Resolve 40 of the 50 tickets.
resolved_ticket_ids = random.sample(range(1, 51), 40)

for resolution_id, ticket_id in enumerate(resolved_ticket_ids, start=1):
    ticket = tickets[ticket_id - 1]
    status = random.choice(["resolved", "rejected", "escalated"])

    resolutions.append({
        "id": resolution_id,
        "ticket_id": ticket_id,
        "resolution_text": resolution_templates[ticket["category"]],
        "resolution_status": status,
        "resolved_by": random.choice([
            "Support Agent 1",
            "Support Agent 2",
            "Senior Support Agent"
        ]),
        "created_at": datetime.now(timezone.utc) -
                      timedelta(days=random.randint(1, 180))
    })

    ticket["status"] = (
        "resolved" if status == "resolved"
        else "escalated" if status == "escalated"
        else "closed"
    )

# -------------------------
# 6. SAVE CSV FILES
# -------------------------

datasets = {
    "customers": customers,
    "products": products,
    "orders": orders,
    "order_items": order_items,
    "tickets": tickets,
    "resolutions": resolutions
}

for name, records in datasets.items():
    output_path = BASE_DIR / (
        "orders" if name == "order_items" else name
    ) / f"{name}.csv"

    pd.DataFrame(records).to_csv(output_path, index=False)

    print(f"Generated {len(records)} records: {output_path}")

print("\nPilot dataset generated successfully!")