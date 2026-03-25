.PHONY: generate run test lint format quality clean docker-run all

# Generate synthetic data
generate:
	python scripts/generate_data.py

# Run full ETL pipeline
run:
	python scripts/run_pipeline.py --entity all

# Run tests
test:
	python -m pytest tests/ -v

# Run tests with coverage
coverage:
	python -m pytest tests/ -v --cov=pipeline --cov-report=term-missing

# Lint with ruff
lint:
	python -m ruff check src/ scripts/ tests/
	python -m ruff format --check src/ scripts/ tests/

# Auto-format with ruff
format:
	python -m ruff format src/ scripts/ tests/
	python -m ruff check --fix src/ scripts/ tests/

# Generate quality report only (requires data/raw/ to be populated)
quality:
	python scripts/run_pipeline.py --entity all

# Remove generated data and DB
clean:
	python -c "import shutil, glob, pathlib; [shutil.rmtree(p, ignore_errors=True) for p in ['data/staging', 'data/processed']]; [pathlib.Path(p).unlink() for p in glob.glob('*.db') + glob.glob('data/*.db')]"

# Run pipeline in Docker
docker-run:
	docker-compose up --build

# Full workflow
all: generate run test quality
