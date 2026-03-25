"""Unit tests for SchemaMapper."""

import pandas as pd
import pytest

from pipeline.transformers.schema_mapper import SchemaMapper


def test_rename_columns():
    df = pd.DataFrame({"old_name": [1, 2], "keep": [3, 4]})
    mapper = SchemaMapper(rename_map={"old_name": "new_name"})
    result = mapper.transform(df)
    assert "new_name" in result.columns
    assert "old_name" not in result.columns


def test_cast_columns():
    df = pd.DataFrame({"price": ["10.5", "20.0"]})
    mapper = SchemaMapper(cast_map={"price": "float"})
    result = mapper.transform(df)
    assert result["price"].dtype == float


def test_select_columns():
    df = pd.DataFrame({"a": [1], "b": [2], "c": [3]})
    mapper = SchemaMapper(select_columns=["a", "c"])
    result = mapper.transform(df)
    assert list(result.columns) == ["a", "c"]
    assert "b" not in result.columns


def test_missing_select_columns_are_skipped():
    df = pd.DataFrame({"a": [1], "b": [2]})
    mapper = SchemaMapper(select_columns=["a", "missing"])
    result = mapper.transform(df)
    assert list(result.columns) == ["a"]


def test_combined_rename_cast_select():
    df = pd.DataFrame({"raw_price": ["5.0", "10.0"], "qty": [1, 2], "extra": ["x", "y"]})
    mapper = SchemaMapper(
        rename_map={"raw_price": "price"},
        cast_map={"price": "float"},
        select_columns=["price", "qty"],
    )
    result = mapper.transform(df)
    assert list(result.columns) == ["price", "qty"]
    assert result["price"].dtype == float
