"""Unit tests for OrderEnricher and CustomerEnricher."""

import pandas as pd
import pytest

from pipeline.transformers.enricher import CustomerEnricher, OrderEnricher


def test_order_enricher_adds_revenue_match(sample_orders_df):
    enricher = OrderEnricher()
    result = enricher.transform(sample_orders_df)
    assert "revenue_match" in result.columns
    # o1: 2 * 99.99 = 199.98 ✓, o2: 1 * 49.95 = 49.95 ✓, o3: 3 * 99.99 = 299.97 ≠ 250.00 ✗
    assert result.loc[result["order_id"] == "o1", "revenue_match"].iloc[0] == True
    assert result.loc[result["order_id"] == "o3", "revenue_match"].iloc[0] == False


def test_order_enricher_adds_order_month(sample_orders_df):
    enricher = OrderEnricher()
    result = enricher.transform(sample_orders_df)
    assert "order_month" in result.columns
    assert result["order_month"].iloc[0] == "2023-03"


def test_order_enricher_adds_price_category(sample_orders_df):
    enricher = OrderEnricher()
    result = enricher.transform(sample_orders_df)
    assert "price_category" in result.columns
    # unit_price 99.99 → medium (50–500)
    assert result.loc[result["order_id"] == "o1", "price_category"].iloc[0] == "medium"


def test_customer_enricher_adds_signup_year(sample_customers_df):
    enricher = CustomerEnricher()
    result = enricher.transform(sample_customers_df)
    assert "signup_year" in result.columns
    assert int(result.loc[result["customer_id"] == "c1", "signup_year"].iloc[0]) == 2022


def test_customer_enricher_normalizes_country(sample_customers_df):
    enricher = CustomerEnricher()
    result = enricher.transform(sample_customers_df)
    assert "country_normalized" in result.columns
    assert result["country_normalized"].iloc[0] == "united states"


def test_enricher_handles_missing_columns():
    """Enricher should not crash when optional columns are absent."""
    df = pd.DataFrame({"order_id": ["o1"], "quantity": [1]})
    enricher = OrderEnricher()
    result = enricher.transform(df)
    assert "order_id" in result.columns
