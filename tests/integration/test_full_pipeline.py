"""Integration test — CSV files → full pipeline → SQLite + quality report."""

import json
from pathlib import Path

import pandas as pd
import pytest

from pipeline.core.context import PipelineContext
from pipeline.core.pipeline import Pipeline
from pipeline.extractors.csv_extractor import CsvExtractor
from pipeline.extractors.json_extractor import JsonExtractor
from pipeline.loaders.csv_loader import CsvLoader
from pipeline.loaders.sqlite_loader import SqliteLoader
from pipeline.models.customer import Customer
from pipeline.models.order import Order
from pipeline.models.payment import Payment
from pipeline.models.product import Product
from pipeline.quality.checks import run_all_checks
from pipeline.quality.reporter import QualityReporter
from pipeline.transformers.cleaner import DataCleaner
from pipeline.transformers.enricher import CustomerEnricher, OrderEnricher
from pipeline.transformers.validator import SchemaValidator


@pytest.fixture()
def csv_files(tmp_path, sample_customers_df, sample_orders_df, sample_products_df):
    """Write sample DataFrames to temp CSV files."""
    customers_path = tmp_path / "customers.csv"
    orders_path = tmp_path / "orders.csv"
    products_path = tmp_path / "products.csv"

    sample_customers_df.to_csv(customers_path, index=False)
    sample_orders_df.to_csv(orders_path, index=False)
    sample_products_df.to_csv(products_path, index=False)

    return {
        "customers": customers_path,
        "orders": orders_path,
        "products": products_path,
    }


def test_customers_pipeline_end_to_end(tmp_path, csv_files):
    """Customers CSV → clean → validate → SQLite."""
    db_path = tmp_path / "pipeline.db"
    ctx = PipelineContext()

    pipeline = Pipeline(
        extractor=CsvExtractor(csv_files["customers"]),
        transformers=[
            DataCleaner(dedup=True),
            SchemaValidator(Customer, drop_invalid=True),
            CustomerEnricher(),
        ],
        loader=SqliteLoader(db_path, "customers", if_exists="replace"),
        context=ctx,
    )

    summary = pipeline.run()

    assert summary["status"] == "success"
    assert summary["rows_extracted"] == 4  # raw rows
    assert summary["rows_loaded"] >= 1

    loader = SqliteLoader(db_path, "customers")
    assert loader.row_count() >= 1


def test_orders_pipeline_end_to_end(tmp_path, csv_files):
    """Orders CSV → clean → validate → enrich → SQLite."""
    db_path = tmp_path / "pipeline.db"
    ctx = PipelineContext()

    pipeline = Pipeline(
        extractor=CsvExtractor(csv_files["orders"]),
        transformers=[
            DataCleaner(dedup=True),
            SchemaValidator(Order, drop_invalid=True),
            OrderEnricher(),
        ],
        loader=SqliteLoader(db_path, "orders", if_exists="replace"),
        context=ctx,
    )

    summary = pipeline.run()
    assert summary["status"] == "success"
    assert summary["rows_loaded"] == 3  # all 3 sample orders are valid

    loader = SqliteLoader(db_path, "orders")
    assert loader.row_count() == 3


def test_products_pipeline_filters_invalid(tmp_path, csv_files):
    """Products CSV → validate → drops negative-price row."""
    db_path = tmp_path / "pipeline.db"

    pipeline = Pipeline(
        extractor=CsvExtractor(csv_files["products"]),
        transformers=[
            DataCleaner(dedup=True),
            SchemaValidator(Product, drop_invalid=True),
        ],
        loader=SqliteLoader(db_path, "products", if_exists="replace"),
    )

    summary = pipeline.run()
    assert summary["status"] == "success"
    # p3 has negative price → rejected; only p1 and p2 loaded
    assert summary["rows_loaded"] == 2


def test_quality_checks_pass_for_clean_orders(sample_orders_df):
    """Quality checks on clean order data should all pass."""
    config = {
        "null_checks": [{"column": "order_id", "threshold": 0.0}],
        "dedup_check": {"subset": ["order_id"]},
        "row_count": {"min_rows": 1},
        "range_checks": [{"column": "quantity", "min_value": 1}],
    }
    results = run_all_checks(sample_orders_df, config)
    failed = [r for r in results if r["status"] == "fail"]
    assert not failed, f"Unexpected failures: {failed}"


def test_quality_reporter_writes_json(tmp_path, sample_customers_df):
    """QualityReporter.write() produces a valid JSON file."""
    reporter = QualityReporter(output_dir=tmp_path / "reports", run_id="test123")
    checks = run_all_checks(
        sample_customers_df,
        {"row_count": {"min_rows": 1}},
    )
    reporter.add_section("customers", checks)
    report_path = reporter.write()

    assert report_path.exists()
    with report_path.open() as f:
        data = json.load(f)

    assert data["run_id"] == "test123"
    assert "summary" in data
    assert "sections" in data
    assert data["summary"]["total_checks"] >= 1


def test_json_extractor_in_pipeline(tmp_path, tmp_json):
    """Payments JSON file flows through pipeline to SQLite."""
    db_path = tmp_path / "pipeline.db"

    pipeline = Pipeline(
        extractor=JsonExtractor(tmp_json, orient="records"),
        transformers=[
            DataCleaner(dedup=True),
            SchemaValidator(Payment, drop_invalid=True),
        ],
        loader=SqliteLoader(db_path, "payments", if_exists="replace"),
    )

    summary = pipeline.run()
    assert summary["status"] == "success"
    assert summary["rows_loaded"] >= 1
