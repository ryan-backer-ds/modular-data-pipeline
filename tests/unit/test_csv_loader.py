"""Unit tests for CsvLoader."""

import pandas as pd
import pytest

from pipeline.loaders.csv_loader import CsvLoader


def test_load_creates_file(tmp_path, sample_customers_df):
    out = tmp_path / "out.csv"
    loader = CsvLoader(out)
    rows = loader.load(sample_customers_df)
    assert out.exists()
    assert rows == len(sample_customers_df)


def test_load_file_is_readable(tmp_path, sample_customers_df):
    out = tmp_path / "out.csv"
    loader = CsvLoader(out)
    loader.load(sample_customers_df)
    result = pd.read_csv(out)
    assert list(result.columns) == list(sample_customers_df.columns)
    assert len(result) == len(sample_customers_df)


def test_load_creates_parent_directories(tmp_path, sample_customers_df):
    out = tmp_path / "nested" / "dir" / "out.csv"
    loader = CsvLoader(out)
    loader.load(sample_customers_df)
    assert out.exists()
