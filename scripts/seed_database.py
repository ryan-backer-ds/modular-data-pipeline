"""Create SQLite tables and seed them with sample data.

Run this after generate_data.py to set up the database schema
without running the full pipeline.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from sqlalchemy import Column, DateTime, Float, Integer, String, Boolean, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session

from pipeline.utils.logger import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)

DB_PATH = PROJECT_ROOT / "data" / "pipeline.db"


class Base(DeclarativeBase):
    pass


def create_tables(engine) -> None:
    """Create all tables using raw SQL for simplicity."""
    ddl_statements = [
        """
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            first_name  TEXT,
            last_name   TEXT,
            email       TEXT,
            phone       TEXT,
            country     TEXT,
            city        TEXT,
            signup_date TEXT,
            is_active   INTEGER,
            signup_year INTEGER,
            country_normalized TEXT
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS products (
            product_id TEXT PRIMARY KEY,
            sku        TEXT,
            name       TEXT,
            category   TEXT,
            price      REAL,
            weight_kg  REAL,
            created_at TEXT
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS orders (
            order_id         TEXT PRIMARY KEY,
            customer_id      TEXT,
            product_id       TEXT,
            quantity         INTEGER,
            unit_price       REAL,
            total_amount     REAL,
            status           TEXT,
            order_date       TEXT,
            shipping_address TEXT,
            revenue_match    INTEGER,
            order_month      TEXT,
            price_category   TEXT
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS payments (
            payment_id TEXT PRIMARY KEY,
            order_id   TEXT,
            method     TEXT,
            amount     REAL,
            currency   TEXT,
            paid_at    TEXT,
            status     TEXT
        )
        """,
    ]

    with engine.connect() as conn:
        for ddl in ddl_statements:
            conn.execute(text(ddl))
        conn.commit()

    logger.info("Database tables created successfully")


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{DB_PATH}")
    create_tables(engine)
    logger.info(f"Database seeded at {DB_PATH}")


if __name__ == "__main__":
    main()
