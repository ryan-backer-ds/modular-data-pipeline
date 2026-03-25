"""Unit tests for SqliteLoader."""

import pandas as pd
import pytest

from pipeline.loaders.sqlite_loader import SqliteLoader


def test_load_writes_rows(tmp_db_path, sample_orders_df):
    loader = SqliteLoader(tmp_db_path, "orders", if_exists="replace")
    rows = loader.load(sample_orders_df)
    assert rows == len(sample_orders_df)


def test_load_row_count(tmp_db_path, sample_orders_df):
    loader = SqliteLoader(tmp_db_path, "orders", if_exists="replace")
    loader.load(sample_orders_df)
    assert loader.row_count() == len(sample_orders_df)


def test_load_append_mode(tmp_db_path, sample_orders_df):
    loader = SqliteLoader(tmp_db_path, "orders", if_exists="replace")
    loader.load(sample_orders_df)
    loader2 = SqliteLoader(tmp_db_path, "orders", if_exists="append")
    loader2.load(sample_orders_df)
    assert loader.row_count() == len(sample_orders_df) * 2


def test_load_empty_dataframe(tmp_db_path):
    df = pd.DataFrame({"a": pd.Series([], dtype="int"), "b": pd.Series([], dtype="str")})
    loader = SqliteLoader(tmp_db_path, "empty_table", if_exists="replace")
    rows = loader.load(df)
    assert rows == 0
