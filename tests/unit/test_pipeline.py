"""Unit tests for the Pipeline orchestrator."""

import pandas as pd
import pytest

from pipeline.core.context import PipelineContext
from pipeline.core.exceptions import PipelineError
from pipeline.core.pipeline import Pipeline
from pipeline.extractors.base import BaseExtractor
from pipeline.loaders.base import BaseLoader
from pipeline.transformers.base import BaseTransformer


class ConstantExtractor(BaseExtractor):
    """Test extractor that returns a fixed DataFrame."""

    def __init__(self, df: pd.DataFrame) -> None:
        self.df = df

    def extract(self) -> pd.DataFrame:
        return self.df.copy()


class FailingExtractor(BaseExtractor):
    """Test extractor that always raises."""

    def extract(self) -> pd.DataFrame:
        raise RuntimeError("extraction failed")


class AddColumnTransformer(BaseTransformer):
    """Test transformer that adds a constant column."""

    def __init__(self, col: str, value) -> None:
        self.col = col
        self.value = value

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df[self.col] = self.value
        return df


class CapturingLoader(BaseLoader):
    """Test loader that captures the DataFrame instead of writing it."""

    def __init__(self) -> None:
        self.loaded: pd.DataFrame | None = None

    def load(self, df: pd.DataFrame) -> int:
        self.loaded = df.copy()
        return len(df)


def test_pipeline_runs_successfully():
    df = pd.DataFrame({"a": [1, 2, 3]})
    loader = CapturingLoader()
    pipeline = Pipeline(
        extractor=ConstantExtractor(df),
        transformers=[AddColumnTransformer("b", 42)],
        loader=loader,
    )
    summary = pipeline.run()
    assert summary["status"] == "success"
    assert summary["rows_extracted"] == 3
    assert summary["rows_loaded"] == 3
    assert loader.loaded is not None
    assert "b" in loader.loaded.columns


def test_pipeline_chains_multiple_transformers():
    df = pd.DataFrame({"x": [10]})
    loader = CapturingLoader()
    pipeline = Pipeline(
        extractor=ConstantExtractor(df),
        transformers=[
            AddColumnTransformer("y", 20),
            AddColumnTransformer("z", 30),
        ],
        loader=loader,
    )
    pipeline.run()
    assert "y" in loader.loaded.columns
    assert "z" in loader.loaded.columns


def test_pipeline_raises_on_extractor_failure():
    loader = CapturingLoader()
    pipeline = Pipeline(
        extractor=FailingExtractor(),
        transformers=[],
        loader=loader,
    )
    with pytest.raises(PipelineError):
        pipeline.run()


def test_pipeline_uses_provided_context():
    ctx = PipelineContext()
    df = pd.DataFrame({"a": [1]})
    loader = CapturingLoader()
    pipeline = Pipeline(
        extractor=ConstantExtractor(df),
        transformers=[],
        loader=loader,
        context=ctx,
    )
    summary = pipeline.run()
    assert summary["run_id"] == ctx.run_id
