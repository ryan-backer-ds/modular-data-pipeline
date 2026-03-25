"""Synthetic e-commerce data generator using Faker.

Generates:
  data/raw/customers.csv  — 5,000 rows
  data/raw/products.csv   — 500 rows
  data/raw/orders.csv     — 20,000 rows
  data/raw/payments.json  — 18,000 rows

Each dataset includes intentional data quality issues so the pipeline
has real work to do.
"""

import json
import random
import sys
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
from faker import Faker

# Ensure project root is on the path when run directly
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from pipeline.utils.file_io import ensure_dir  # noqa: E402
from pipeline.utils.logger import configure_logging, get_logger  # noqa: E402

configure_logging()
logger = get_logger(__name__)

fake = Faker()
random.seed(42)
Faker.seed(42)

RAW_DIR = PROJECT_ROOT / "data" / "raw"
SAMPLE_DIR = PROJECT_ROOT / "data" / "sample"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def rand_date(start: date, end: date) -> date:
    """Return a random date between start and end (inclusive)."""
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


def rand_datetime(start: datetime, end: datetime) -> datetime:
    """Return a random datetime between start and end."""
    delta = (end - start).total_seconds()
    return start + timedelta(seconds=random.random() * delta)


COUNTRIES_MIXED = [
    "United States", "Germany", "DE", "France", "FR",
    "United Kingdom", "GB", "Canada", "CA", "Australia",
    "AU", "Japan", "JP", "Brazil", "BR", "India", "IN",
    "Mexico", "MX", "Spain", "ES",
]

CATEGORIES = ["Electronics", "Clothing", "Home", "Books", "Sports"]
ORDER_STATUSES = ["pending", "confirmed", "shipped", "delivered", "cancelled", "returned"]


# ---------------------------------------------------------------------------
# Customers
# ---------------------------------------------------------------------------

def generate_customers(n: int = 5_000) -> pd.DataFrame:
    """Generate n customer records with ~3% email duplicates and ~10% null phones."""
    logger.info(f"Generating {n:,} customers...")

    records = []
    emails: list[str] = []

    for _ in range(n):
        email = fake.email()
        # ~3% chance of reusing an existing email (duplicate)
        if emails and random.random() < 0.03:
            email = random.choice(emails)
        else:
            emails.append(email)

        phone = fake.phone_number() if random.random() > 0.10 else None

        records.append({
            "customer_id": str(uuid.uuid4()),
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "email": email,
            "phone": phone,
            "country": random.choice(COUNTRIES_MIXED),
            "city": fake.city(),
            "signup_date": rand_date(date(2020, 1, 1), date(2024, 12, 31)).isoformat(),
            "is_active": random.choice([True, True, True, False]),
        })

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------

def generate_products(n: int = 500) -> pd.DataFrame:
    """Generate n product records with ~2% duplicate SKUs, ~1% null price, ~0.5% negative price."""
    logger.info(f"Generating {n:,} products...")

    skus: list[str] = []
    records = []

    for _ in range(n):
        sku = f"SKU-{fake.bothify('?????').upper()}"
        if skus and random.random() < 0.02:
            sku = random.choice(skus)
        else:
            skus.append(sku)

        price: float | None
        r = random.random()
        if r < 0.01:
            price = None
        elif r < 0.015:
            price = -round(random.uniform(1, 100), 2)   # intentional negative
        else:
            price = round(random.uniform(5, 2000), 2)

        weight: float | None = (
            round(random.uniform(0.1, 50.0), 2) if random.random() > 0.02 else None
        )

        records.append({
            "product_id": str(uuid.uuid4()),
            "sku": sku,
            "name": fake.catch_phrase(),
            "category": random.choice(CATEGORIES),
            "price": price,
            "weight_kg": weight,
            "created_at": rand_datetime(
                datetime(2018, 1, 1), datetime(2024, 12, 31)
            ).isoformat(),
        })

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

def generate_orders(
    n: int = 20_000,
    customer_ids: list[str] = None,
    product_prices: dict[str, float] = None,
) -> pd.DataFrame:
    """Generate n order records with intentional data quality issues.

    Issues:
      - ~1% orphan customer_ids
      - ~3% unit_price mismatches vs product catalog
      - ~2% total_amount != qty * unit_price
      - ~0.5% future order_dates
    """
    logger.info(f"Generating {n:,} orders...")

    customer_ids = customer_ids or [str(uuid.uuid4()) for _ in range(100)]
    product_ids = list(product_prices.keys()) if product_prices else [str(uuid.uuid4()) for _ in range(50)]
    product_prices = product_prices or {}

    start_dt = datetime(2021, 1, 1)
    end_dt = datetime(2024, 12, 31)
    future_dt = datetime(2026, 6, 1)

    records = []
    for _ in range(n):
        # ~1% orphan customer
        if random.random() < 0.01:
            cid = str(uuid.uuid4())
        else:
            cid = random.choice(customer_ids)

        pid = random.choice(product_ids)
        qty = random.randint(1, 10)
        catalog_price = product_prices.get(pid, round(random.uniform(5, 2000), 2))

        # ~3% price mismatch
        unit_price = catalog_price if random.random() > 0.03 else round(catalog_price * random.uniform(0.5, 1.5), 2)

        expected_total = round(qty * unit_price, 2)
        # ~2% total mismatch
        total_amount = expected_total if random.random() > 0.02 else round(expected_total * random.uniform(0.8, 1.2), 2)

        # ~0.5% future dates
        if random.random() < 0.005:
            order_date = rand_datetime(datetime(2025, 1, 1), future_dt)
        else:
            order_date = rand_datetime(start_dt, end_dt)

        records.append({
            "order_id": str(uuid.uuid4()),
            "customer_id": cid,
            "product_id": pid,
            "quantity": qty,
            "unit_price": unit_price,
            "total_amount": total_amount,
            "status": random.choice(ORDER_STATUSES),
            "order_date": order_date.isoformat(),
            "shipping_address": fake.address().replace("\n", ", "),
        })

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Payments
# ---------------------------------------------------------------------------

def generate_payments(
    n: int = 18_000,
    order_ids: list[str] = None,
) -> list[dict]:
    """Generate n payment records (intentionally fewer than orders).

    Issues:
      - ~3% amount mismatches vs order total
      - ~5% null paid_at (unpaid)
    """
    logger.info(f"Generating {n:,} payments...")

    order_ids = order_ids or [str(uuid.uuid4()) for _ in range(100)]
    methods = ["credit_card", "debit_card", "paypal", "bank_transfer", "crypto"]
    currencies = ["USD", "EUR", "GBP"]
    statuses = ["completed", "pending", "failed", "refunded"]

    records = []
    for _ in range(n):
        order_id = random.choice(order_ids)
        amount = round(random.uniform(5, 5000), 2)
        # ~3% amount mismatch (not adjusting to order total here — intentional)
        if random.random() < 0.03:
            amount = round(amount * random.uniform(0.7, 1.3), 2)

        paid_at = (
            rand_datetime(datetime(2021, 1, 1), datetime(2024, 12, 31)).isoformat()
            if random.random() > 0.05
            else None
        )

        records.append({
            "payment_id": str(uuid.uuid4()),
            "order_id": order_id,
            "method": random.choice(methods),
            "amount": amount,
            "currency": random.choice(currencies),
            "paid_at": paid_at,
            "status": random.choice(statuses),
        })

    return records


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    ensure_dir(RAW_DIR)
    ensure_dir(SAMPLE_DIR)

    # Customers
    customers_df = generate_customers(5_000)
    customers_df.to_csv(RAW_DIR / "customers.csv", index=False)
    customers_df.head(50).to_csv(SAMPLE_DIR / "customers_sample.csv", index=False)
    logger.info(f"customers.csv: {len(customers_df):,} rows")

    # Products
    products_df = generate_products(500)
    products_df.to_csv(RAW_DIR / "products.csv", index=False)
    products_df.head(20).to_csv(SAMPLE_DIR / "products_sample.csv", index=False)
    logger.info(f"products.csv: {len(products_df):,} rows")

    # Build price lookup for orders
    valid_prices = products_df.dropna(subset=["price"])
    valid_prices = valid_prices[valid_prices["price"] > 0]
    price_map = dict(zip(valid_prices["product_id"], valid_prices["price"]))
    customer_ids = customers_df["customer_id"].tolist()

    # Orders
    orders_df = generate_orders(20_000, customer_ids=customer_ids, product_prices=price_map)
    orders_df.to_csv(RAW_DIR / "orders.csv", index=False)
    orders_df.head(50).to_csv(SAMPLE_DIR / "orders_sample.csv", index=False)
    logger.info(f"orders.csv: {len(orders_df):,} rows")

    # Payments
    order_ids = orders_df["order_id"].tolist()
    payments = generate_payments(18_000, order_ids=order_ids)
    (RAW_DIR / "payments.json").write_text(
        json.dumps(payments, indent=2), encoding="utf-8"
    )
    # Sample as JSON
    sample_payments = payments[:50]
    (SAMPLE_DIR / "payments_sample.json").write_text(
        json.dumps(sample_payments, indent=2), encoding="utf-8"
    )
    logger.info(f"payments.json: {len(payments):,} rows")

    logger.info("Data generation complete.")


if __name__ == "__main__":
    main()
