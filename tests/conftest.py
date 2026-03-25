"""Shared pytest fixtures for unit and integration tests."""

import json
from pathlib import Path

import pandas as pd
import pytest


@pytest.fixture()
def sample_customers_df() -> pd.DataFrame:
    """Small customers DataFrame for unit tests."""
    return pd.DataFrame({
        "customer_id": ["c1", "c2", "c3", "c1"],  # c1 is a duplicate
        "first_name": ["Alice", "Bob", "Carol", "Alice"],
        "last_name": ["Smith", "Jones", "Brown", "Smith"],
        "email": ["alice@example.com", "bob@example.com", "carol@example.com", "alice@example.com"],
        "phone": ["+1-555-0100", None, "+1-555-0102", "+1-555-0100"],
        "country": ["United States", "Germany", "France", "United States"],
        "city": ["New York", "Berlin", "Paris", "New York"],
        "signup_date": ["2022-01-15", "2022-03-20", "2023-07-04", "2022-01-15"],
        "is_active": [True, True, False, True],
    })


@pytest.fixture()
def sample_products_df() -> pd.DataFrame:
    """Small products DataFrame for unit tests."""
    return pd.DataFrame({
        "product_id": ["p1", "p2", "p3"],
        "sku": ["SKU-AAAAA", "SKU-BBBBB", "SKU-CCCCC"],
        "name": ["Widget A", "Gadget B", "Doohickey C"],
        "category": ["Electronics", "Clothing", "Home"],
        "price": [99.99, 49.95, -5.00],   # p3 has a negative price (intentional error)
        "weight_kg": [0.5, None, 1.2],
        "created_at": [
            "2023-01-01T00:00:00",
            "2023-06-15T12:00:00",
            "2023-09-30T08:00:00",
        ],
    })


@pytest.fixture()
def sample_orders_df() -> pd.DataFrame:
    """Small orders DataFrame for unit tests."""
    return pd.DataFrame({
        "order_id": ["o1", "o2", "o3"],
        "customer_id": ["c1", "c2", "c3"],
        "product_id": ["p1", "p2", "p1"],
        "quantity": [2, 1, 3],
        "unit_price": [99.99, 49.95, 99.99],
        "total_amount": [199.98, 49.95, 250.00],  # o3 has a mismatch
        "status": ["delivered", "pending", "shipped"],
        "order_date": [
            "2023-03-10T10:00:00",
            "2023-07-22T14:30:00",
            "2024-01-05T09:15:00",
        ],
        "shipping_address": [
            "123 Main St, Springfield",
            "456 Oak Ave, Shelbyville",
            "789 Pine Rd, Capital City",
        ],
    })


@pytest.fixture()
def sample_payments_df() -> pd.DataFrame:
    """Small payments DataFrame for unit tests."""
    return pd.DataFrame({
        "payment_id": ["pay1", "pay2", "pay3"],
        "order_id": ["o1", "o2", "o3"],
        "method": ["credit_card", "paypal", "debit_card"],
        "amount": [199.98, 49.95, 250.00],
        "currency": ["USD", "EUR", "GBP"],
        "paid_at": ["2023-03-10T11:00:00", None, "2024-01-05T10:00:00"],
        "status": ["completed", "pending", "completed"],
    })


@pytest.fixture()
def tmp_csv(tmp_path: Path, sample_customers_df: pd.DataFrame) -> Path:
    """Write sample customers to a temp CSV and return the path."""
    p = tmp_path / "customers.csv"
    sample_customers_df.to_csv(p, index=False)
    return p


@pytest.fixture()
def tmp_json(tmp_path: Path, sample_payments_df: pd.DataFrame) -> Path:
    """Write sample payments to a temp JSON file and return the path."""
    p = tmp_path / "payments.json"
    records = sample_payments_df.to_dict(orient="records")
    p.write_text(json.dumps(records), encoding="utf-8")
    return p


@pytest.fixture()
def tmp_db_path(tmp_path: Path) -> Path:
    """Return a path for a temporary SQLite database."""
    return tmp_path / "test_pipeline.db"
