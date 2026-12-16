
import sys
from pathlib import Path
from decimal import Decimal

import pandas as pd

# Add project root to Python path
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from backend.app.database.connection import SessionLocal
from backend.app.models.models import (
    Customer,
    Product,
    Order,
    OrderItem,
    SupportTicket,
    TicketResolution
)

DATA_DIR = ROOT_DIR / "data" / "raw"


def load_csv(folder, filename):
    path = DATA_DIR / folder / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing dataset: {path}")

    df = pd.read_csv(path)

    # Convert missing values to None and timestamps to Python datetime
    records = []

    for record in df.to_dict(orient="records"):
        cleaned = {}

        for key, value in record.items():
            if pd.isna(value):
                value = None
            elif isinstance(value, pd.Timestamp):
                value = value.to_pydatetime()

            cleaned[key] = value

        records.append(cleaned)

    return records


def insert_records(db, model, records, decimal_fields=None):
    decimal_fields = decimal_fields or []

    for record in records:
        for field in decimal_fields:
            if record.get(field) is not None:
                record[field] = Decimal(str(record[field]))

        # Merge makes rerunning this pilot loader safer
        db.merge(model(**record))

    db.flush()
    print(f"Loaded {len(records)} {model.__name__} records")


def load_dataset():
    db = SessionLocal()

    try:
        # Insert parent records before dependent records
        customers = load_csv("customers", "customers.csv")
        products = load_csv("products", "products.csv")
        orders = load_csv("orders", "orders.csv")
        order_items = load_csv("orders", "order_items.csv")
        tickets = load_csv("tickets", "tickets.csv")
        resolutions = load_csv("resolutions", "resolutions.csv")

        insert_records(db, Customer, customers)

        insert_records(
            db, Product, products,
            decimal_fields=["price"]
        )

        insert_records(
            db, Order, orders,
            decimal_fields=["total_amount"]
        )

        insert_records(
            db, OrderItem, order_items,
            decimal_fields=["unit_price"]
        )

        insert_records(db, SupportTicket, tickets)
        insert_records(db, TicketResolution, resolutions)

        db.commit()
        print("\nAll datasets loaded successfully!")

    except Exception as error:
        db.rollback()
        print(f"\nDataset loading failed: {error}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    load_dataset()
