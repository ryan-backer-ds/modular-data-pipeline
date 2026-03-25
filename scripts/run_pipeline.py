"""CLI entry point for the modular data pipeline.

Usage:
    python scripts/run_pipeline.py [--entity {customers,products,orders,payments,all}]
                                   [--config config/settings.yaml]
"""

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from pipeline.core.context import PipelineContext  # noqa: E402
from pipeline.core.pipeline import Pipeline  # noqa: E402
from pipeline.extractors.csv_extractor import CsvExtractor  # noqa: E402
from pipeline.extractors.json_extractor import JsonExtractor  # noqa: E402
from pipeline.loaders.csv_loader import CsvLoader  # noqa: E402
from pipeline.loaders.parquet_loader import ParquetLoader  # noqa: E402
from pipeline.loaders.sqlite_loader import SqliteLoader  # noqa: E402
from pipeline.models.customer import Customer  # noqa: E402
from pipeline.models.order import Order  # noqa: E402
from pipeline.models.payment import Payment  # noqa: E402
from pipeline.models.product import Product  # noqa: E402
from pipeline.quality.checks import run_all_checks  # noqa: E402
from pipeline.quality.reporter import QualityReporter  # noqa: E402
from pipeline.transformers.cleaner import DataCleaner  # noqa: E402
from pipeline.transformers.enricher import CustomerEnricher, OrderEnricher  # noqa: E402
from pipeline.transformers.schema_mapper import SchemaMapper  # noqa: E402
from pipeline.transformers.validator import SchemaValidator  # noqa: E402
from pipeline.utils.file_io import read_yaml  # noqa: E402
from pipeline.utils.logger import configure_logging, get_logger  # noqa: E402

configure_logging()
logger = get_logger(__name__)


def load_config(config_path: Path) -> dict:
    """Load settings YAML."""
    return read_yaml(config_path)


def build_customers_pipeline(cfg: dict, ctx: PipelineContext) -> Pipeline:
    """Construct the customers ETL pipeline."""
    raw = PROJECT_ROOT / cfg["paths"]["raw_dir"] / "customers.csv"
    processed = PROJECT_ROOT / cfg["paths"]["processed_dir"]
    db = PROJECT_ROOT / cfg["database"]["sqlite_path"]

    return Pipeline(
        extractor=CsvExtractor(raw),
        transformers=[
            DataCleaner(dedup=True, strip_whitespace=True),
            SchemaValidator(Customer, drop_invalid=True),
            CustomerEnricher(),
        ],
        loader=SqliteLoader(db, "customers", if_exists="replace"),
        context=ctx,
    )


def build_products_pipeline(cfg: dict, ctx: PipelineContext) -> Pipeline:
    """Construct the products ETL pipeline."""
    raw = PROJECT_ROOT / cfg["paths"]["raw_dir"] / "products.csv"
    db = PROJECT_ROOT / cfg["database"]["sqlite_path"]

    return Pipeline(
        extractor=CsvExtractor(raw),
        transformers=[
            DataCleaner(dedup=True, strip_whitespace=True),
            SchemaValidator(Product, drop_invalid=True),
        ],
        loader=SqliteLoader(db, "products", if_exists="replace"),
        context=ctx,
    )


def build_orders_pipeline(cfg: dict, ctx: PipelineContext) -> Pipeline:
    """Construct the orders ETL pipeline."""
    raw = PROJECT_ROOT / cfg["paths"]["raw_dir"] / "orders.csv"
    db = PROJECT_ROOT / cfg["database"]["sqlite_path"]

    return Pipeline(
        extractor=CsvExtractor(raw),
        transformers=[
            DataCleaner(dedup=True, strip_whitespace=True),
            SchemaValidator(Order, drop_invalid=True),
            OrderEnricher(),
        ],
        loader=SqliteLoader(db, "orders", if_exists="replace"),
        context=ctx,
    )


def build_payments_pipeline(cfg: dict, ctx: PipelineContext) -> Pipeline:
    """Construct the payments ETL pipeline."""
    raw = PROJECT_ROOT / cfg["paths"]["raw_dir"] / "payments.json"
    db = PROJECT_ROOT / cfg["database"]["sqlite_path"]

    return Pipeline(
        extractor=JsonExtractor(raw, orient="records"),
        transformers=[
            DataCleaner(dedup=True, strip_whitespace=True),
            SchemaValidator(Payment, drop_invalid=True),
        ],
        loader=SqliteLoader(db, "payments", if_exists="replace"),
        context=ctx,
    )


PIPELINE_BUILDERS = {
    "customers": build_customers_pipeline,
    "products": build_products_pipeline,
    "orders": build_orders_pipeline,
    "payments": build_payments_pipeline,
}

QUALITY_CONFIGS = {
    "customers": {
        "null_checks": [
            {"column": "email", "threshold": 0.05},
            {"column": "customer_id", "threshold": 0.0},
        ],
        "dedup_check": {"subset": ["customer_id"]},
        "row_count": {"min_rows": 100},
    },
    "products": {
        "null_checks": [{"column": "price", "threshold": 0.05}],
        "dedup_check": {"subset": ["product_id"]},
        "range_checks": [{"column": "price", "min_value": 0}],
        "row_count": {"min_rows": 10},
    },
    "orders": {
        "null_checks": [{"column": "order_id", "threshold": 0.0}],
        "dedup_check": {"subset": ["order_id"]},
        "range_checks": [
            {"column": "quantity", "min_value": 1},
            {"column": "total_amount", "min_value": 0},
        ],
        "row_count": {"min_rows": 100},
    },
    "payments": {
        "null_checks": [{"column": "payment_id", "threshold": 0.0}],
        "dedup_check": {"subset": ["payment_id"]},
        "range_checks": [{"column": "amount", "min_value": 0}],
        "row_count": {"min_rows": 100},
    },
}


def run_entity(entity: str, cfg: dict, ctx: PipelineContext) -> None:
    """Run one entity pipeline end-to-end with quality reporting."""
    logger.info(f"Starting pipeline for: {entity}", extra={"entity": entity})

    builder = PIPELINE_BUILDERS[entity]
    pipeline = builder(cfg, ctx)
    summary = pipeline.run()

    # Pull data back out for quality checks by re-extracting (lightweight)
    extractor = pipeline.extractor
    import pandas as pd
    try:
        df_raw = extractor.extract()
    except Exception:
        df_raw = pd.DataFrame()

    reporter = QualityReporter(
        output_dir=PROJECT_ROOT / cfg["paths"]["processed_dir"] / "reports",
        run_id=ctx.run_id,
    )
    checks = run_all_checks(df_raw, QUALITY_CONFIGS.get(entity, {}))
    reporter.add_section(entity, checks)
    report_path = reporter.write(filename=f"quality_{entity}_{ctx.run_id[:8]}.json")

    logger.info(
        f"Pipeline [{entity}] done: {summary}",
        extra={"entity": entity, "report": str(report_path)},
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the modular data pipeline")
    parser.add_argument(
        "--entity",
        choices=["customers", "products", "orders", "payments", "all"],
        default="all",
        help="Which entity to process (default: all)",
    )
    parser.add_argument(
        "--config",
        default=str(PROJECT_ROOT / "config" / "settings.yaml"),
        help="Path to settings.yaml",
    )
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    ctx = PipelineContext(config=cfg)

    entities = list(PIPELINE_BUILDERS.keys()) if args.entity == "all" else [args.entity]

    for entity in entities:
        try:
            run_entity(entity, cfg, ctx)
        except Exception as exc:
            logger.error(f"Pipeline failed for {entity}: {exc}", extra={"entity": entity})
            sys.exit(1)

    logger.info("All pipelines complete.", extra={"run_id": ctx.run_id})


if __name__ == "__main__":
    main()
