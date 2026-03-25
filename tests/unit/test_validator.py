"""Unit tests for SchemaValidator."""

import pandas as pd
import pytest

from pipeline.models.customer import Customer
from pipeline.models.product import Product
from pipeline.transformers.validator import SchemaValidator


def test_valid_rows_pass_through(sample_customers_df):
    # Use just the 3 unique, valid rows
    df = sample_customers_df.drop_duplicates(subset=["customer_id"])
    validator = SchemaValidator(Customer)
    result = validator.transform(df)
    # All 3 should pass (email is valid format)
    assert len(result) == 3


def test_invalid_rows_are_dropped():
    df = pd.DataFrame({
        "product_id": ["p1", "p2"],
        "sku": ["SKU-A", "SKU-B"],
        "name": ["Widget", "Gadget"],
        "category": ["Electronics", "INVALID_CATEGORY"],  # p2 is invalid
        "price": [10.0, 20.0],
        "weight_kg": [0.5, 1.0],
        "created_at": ["2023-01-01T00:00:00", "2023-01-02T00:00:00"],
    })
    validator = SchemaValidator(Product, drop_invalid=True)
    result = validator.transform(df)
    assert len(result) == 1
    assert result.iloc[0]["product_id"] == "p1"


def test_empty_dataframe_returns_empty():
    df = pd.DataFrame(columns=["customer_id", "email"])
    validator = SchemaValidator(Customer)
    result = validator.transform(df)
    assert result.empty


def test_negative_price_rejected(sample_products_df):
    validator = SchemaValidator(Product)
    result = validator.transform(sample_products_df)
    # p3 has a negative price — should be rejected
    assert "p3" not in result["product_id"].values
