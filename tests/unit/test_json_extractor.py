"""Unit tests for JsonExtractor."""

import pandas as pd
import pytest

from pipeline.core.exceptions import ExtractionError
from pipeline.extractors.json_extractor import JsonExtractor


def test_extract_reads_json(tmp_json):
    extractor = JsonExtractor(tmp_json, orient="records")
    df = extractor.extract()
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 3


def test_extract_missing_file(tmp_path):
    extractor = JsonExtractor(tmp_path / "missing.json")
    with pytest.raises(ExtractionError, match="not found"):
        extractor.extract()


def test_extract_returns_expected_columns(tmp_json):
    extractor = JsonExtractor(tmp_json, orient="records")
    df = extractor.extract()
    assert "payment_id" in df.columns
    assert "order_id" in df.columns
