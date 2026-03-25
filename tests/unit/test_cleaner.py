"""Unit tests for DataCleaner."""

import pandas as pd
import pytest

from pipeline.transformers.cleaner import DataCleaner


def test_dedup_removes_duplicate_rows(sample_customers_df):
    cleaner = DataCleaner(dedup=True)
    result = cleaner.transform(sample_customers_df)
    assert len(result) == 3  # 4 rows minus 1 duplicate


def test_dedup_disabled_keeps_duplicates(sample_customers_df):
    cleaner = DataCleaner(dedup=False)
    result = cleaner.transform(sample_customers_df)
    assert len(result) == 4


def test_strip_whitespace(sample_customers_df):
    df = sample_customers_df.copy()
    df.loc[0, "first_name"] = "  Alice  "
    cleaner = DataCleaner(strip_whitespace=True, dedup=False)
    result = cleaner.transform(df)
    assert result.loc[0, "first_name"] == "Alice"


def test_cast_map(sample_customers_df):
    cleaner = DataCleaner(cast_map={"is_active": "int"}, dedup=False)
    result = cleaner.transform(sample_customers_df)
    assert result["is_active"].dtype in (int, "int64", "int32")


def test_fill_values(sample_customers_df):
    cleaner = DataCleaner(fill_values={"phone": "UNKNOWN"}, dedup=False)
    result = cleaner.transform(sample_customers_df)
    assert result["phone"].isna().sum() == 0
    assert "UNKNOWN" in result["phone"].values


def test_null_threshold_drops_high_null_column():
    df = pd.DataFrame({
        "a": [1, 2, 3],
        "b": [None, None, None],  # 100% null
    })
    cleaner = DataCleaner(null_threshold=0.5, dedup=False)
    result = cleaner.transform(df)
    assert "b" not in result.columns
    assert "a" in result.columns
