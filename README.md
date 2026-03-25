# Modular Data Pipeline

A production-style, modular ETL pipeline for e-commerce data — demonstrating clean architecture, data quality checks, Pydantic validation, and Docker deployment.

![Python](https://img.shields.io/badge/python-3.11+-blue)
![pandas](https://img.shields.io/badge/pandas-2.x-green)
![Pydantic](https://img.shields.io/badge/pydantic-v2-red)
![SQLAlchemy](https://img.shields.io/badge/sqlalchemy-2.x-orange)
![pytest](https://img.shields.io/badge/tested-pytest-yellow)

---

## Architecture

```mermaid
flowchart LR
    subgraph Extract
        CSV[CSV Files]
        JSON[JSON Files]
    end
    subgraph Transform
        CL[DataCleaner\ndedup · types · nulls]
        VA[SchemaValidator\nPydantic models]
        EN[Enricher\nderived columns]
    end
    subgraph Load
        SQ[(SQLite DB)]
        PQ[Parquet Files]
        OUT[CSV Files]
    end
    subgraph Quality
        QC[Quality Checks]
        QR[JSON Report]
    end

    CSV --> CL
    JSON --> CL
    CL --> VA --> EN --> SQ
    EN --> PQ
    SQ --> QC --> QR
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -e ".[dev]"

# 2. Generate synthetic data
python scripts/generate_data.py

# 3. Run the full pipeline
python scripts/run_pipeline.py --entity all
```

Or with Docker:

```bash
docker-compose up --build
```

---

## Project Structure

```
modular-data-pipeline/
├── config/               # YAML config (settings, logging, sources)
├── data/
│   ├── raw/              # Immutable landing zone
│   ├── staging/          # Cleaned intermediate
│   ├── processed/        # Final analysis-ready output
│   └── sample/           # Small committed samples
├── scripts/
│   ├── generate_data.py  # Faker-based synthetic data generator
│   ├── run_pipeline.py   # CLI entry point
│   └── seed_database.py  # Schema creation helper
├── src/pipeline/
│   ├── core/             # Pipeline orchestrator, context, registry
│   ├── extractors/       # CSV, JSON, DB, API extractors
│   ├── transformers/     # Cleaner, Validator, Enricher, SchemaMapper
│   ├── loaders/          # SQLite, CSV, Parquet, PostgreSQL loaders
│   ├── models/           # Pydantic schemas (Order, Customer, Product)
│   ├── quality/          # Data quality checks and JSON reporter
│   └── utils/            # Logger, retry, timer, file_io, profiler
└── tests/
    ├── unit/             # Per-module unit tests
    └── integration/      # Full pipeline integration tests
```

---

## Pipeline Stages

| Stage | Component | What it does |
|-------|-----------|--------------|
| **Extract** | `CsvExtractor` / `JsonExtractor` | Reads raw files from `data/raw/` into DataFrames |
| **Clean** | `DataCleaner` | Deduplicates rows, strips whitespace, casts types, imputes nulls |
| **Validate** | `SchemaValidator` | Validates each row against Pydantic models; drops invalid rows |
| **Enrich** | `OrderEnricher` / `CustomerEnricher` | Adds computed columns (`revenue_match`, `order_month`, `price_category`) |
| **Load** | `SqliteLoader` / `CsvLoader` | Persists to SQLite + CSV/Parquet |
| **Quality** | `run_all_checks` + `QualityReporter` | Runs null-rate, dedup, range, and row-count checks; writes JSON report |

---

## Synthetic Data

`scripts/generate_data.py` produces realistic e-commerce data with **intentional quality issues** so the pipeline has real work to do:

| File | Rows | Issues |
|------|------|--------|
| `customers.csv` | 5,000 | ~3% duplicate emails, ~10% null phones |
| `products.csv` | 500 | ~2% duplicate SKUs, ~1% null price, ~0.5% negative price |
| `orders.csv` | 20,000 | ~1% orphan customer IDs, ~3% price mismatches, ~0.5% future dates |
| `payments.json` | 18,000 | Fewer than orders (unpaid), ~5% null `paid_at`, ~3% amount mismatch |

---

## Sample Quality Report

```json
{
  "run_id": "abc123",
  "generated_at": "2024-01-15T10:30:00Z",
  "summary": {
    "total_checks": 8,
    "passed": 7,
    "failed": 1,
    "pass_rate": 0.875
  },
  "sections": {
    "orders": [
      {"check": "null_rate", "column": "order_id", "null_rate": 0.0, "status": "pass"},
      {"check": "no_duplicates", "duplicate_count": 0, "status": "pass"},
      {"check": "row_count", "row_count": 18432, "min_rows": 100, "status": "pass"}
    ]
  }
}
```

---

## Makefile Commands

```bash
make generate    # Generate synthetic raw data
make run         # Run full ETL pipeline
make test        # Run pytest -v
make coverage    # Run tests with coverage report
make lint        # Ruff check + format check
make format      # Auto-format with ruff
make quality     # Generate quality report
make clean       # Remove staging/processed data and DB
make docker-run  # Run in Docker
make all         # generate + run + test + quality
```

---

## How to Extend

**Add a new extractor:**
1. Create `src/pipeline/extractors/my_extractor.py`
2. Subclass `BaseExtractor` and implement `extract() -> pd.DataFrame`

**Add a new transformer:**
1. Create `src/pipeline/transformers/my_transformer.py`
2. Subclass `BaseTransformer` and implement `transform(df) -> pd.DataFrame`
3. Append it to the transformer list in `run_pipeline.py`

**Switch from SQLite to PostgreSQL:**
1. Update `config/settings.yaml`: `sqlite_path` → `db_url`
2. Replace `SqliteLoader` with `PostgresLoader` in `run_pipeline.py` — no other changes needed

---

## What This Demonstrates

- **Strategy pattern** — swap any extractor/transformer/loader without touching pipeline logic
- **Config-driven** — change sources, targets, or thresholds in YAML only
- **Pydantic v2 validation** — row-level schema enforcement with structured error logging
- **Medallion architecture** — raw → staging → processed data layers
- **Structured JSON logging** — every step emits machine-parseable logs with `run_id`
- **Data quality framework** — pluggable checks with a JSON report per run
- **Full test suite** — 45 tests (unit + integration), no mocks on the data layer
- **Docker deployment** — single `docker-compose up` runs the whole pipeline

---

## Tech Stack

| Library | Purpose |
|---------|---------|
| pandas | DataFrame operations |
| pydantic v2 | Schema validation |
| SQLAlchemy 2 | Database abstraction |
| Faker | Synthetic data generation |
| PyArrow | Parquet support |
| pytest | Unit & integration testing |
| PyYAML | Config management |
| ruff | Linting & formatting |
