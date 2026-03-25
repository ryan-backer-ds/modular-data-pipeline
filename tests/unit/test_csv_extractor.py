"""Unit tests for CsvExtractor."""

import pandas as pd
import pytest

from pipeline.core.exceptions import ExtractionError
from pipeline.extractors.csv_extractor import CsvExtractor


def test_extract_reads_csv(tmp_csv):
    extractor = CsvExtractor(tmp_csv)
    df = extractor.extract()
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 4  # sample has 4 rows (including duplicate)


def test_extract_missing_file(tmp_path):
    extractor = CsvExtractor(tmp_path / "nonexistent.csv")
    with pytest.raises(ExtractionError, match="not found"):
        extractor.extract()


def test_extract_passes_kwargs(tmp_csv):
    extractor = CsvExtractor(tmp_csv, nrows=2)
    df = extractor.extract()
    assert len(df) == 2


def test_extract_returns_expected_columns(tmp_csv):
    extractor = CsvExtractor(tmp_csv)
    df = extractor.extract()
    assert "customer_id" in df.columns
    assert "email" in df.columns
