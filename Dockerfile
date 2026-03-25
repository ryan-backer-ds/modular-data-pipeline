FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY pyproject.toml .
COPY src/ src/

RUN pip install --no-cache-dir -e .

# Copy rest of project
COPY config/ config/
COPY scripts/ scripts/
COPY data/sample/ data/sample/

# Create data directories
RUN mkdir -p data/raw data/staging data/processed

# Default: generate data then run pipeline
CMD ["sh", "-c", "python scripts/generate_data.py && python scripts/run_pipeline.py"]
