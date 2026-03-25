"""Data cleaning transformer — dedup, nulls, types, whitespace."""

import logging

import pandas as pd

from pipeline.transformers.base import BaseTransformer

logger = logging.getLogger(__name__)


class DataCleaner(BaseTransformer):
    """Applies standard cleaning operations to a raw DataFrame.

    Operations (each can be toggled):
      - Strip leading/trailing whitespace from string columns
      - Drop fully-duplicate rows
      - Drop columns that exceed a null threshold
      - Cast columns to specified dtypes

    Args:
        dedup: Whether to drop fully duplicate rows.
        strip_whitespace: Whether to strip string columns.
        null_threshold: Drop columns whose null rate exceeds this (0–1).
        cast_map: Dict of {column: dtype} for explicit casts.
        fill_values: Dict of {column: fill_value} for null imputation.
    """

    def __init__(
        self,
        dedup: bool = True,
        strip_whitespace: bool = True,
        null_threshold: float = 1.0,
        cast_map: dict[str, str] | None = None,
        fill_values: dict[str, object] | None = None,
    ) -> None:
        self.dedup = dedup
        self.strip_whitespace = strip_whitespace
        self.null_threshold = null_threshold
        self.cast_map = cast_map or {}
        self.fill_values = fill_values or {}

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean the DataFrame.

        Args:
            df: Raw input DataFrame.

        Returns:
            Cleaned DataFrame.
        """
        before = len(df)
        df = df.copy()

        if self.strip_whitespace:
            str_cols = df.select_dtypes(include="object").columns
            df[str_cols] = df[str_cols].apply(
                lambda s: s.str.strip() if s.dtype == object else s
            )

        if self.dedup:
            df = df.drop_duplicates()
            dropped = before - len(df)
            if dropped:
                logger.info(f"DataCleaner: dropped {dropped:,} duplicate rows")

        if self.null_threshold < 1.0:
            null_rates = df.isna().mean()
            cols_to_drop = null_rates[null_rates > self.null_threshold].index.tolist()
            if cols_to_drop:
                df = df.drop(columns=cols_to_drop)
                logger.info(f"DataCleaner: dropped high-null columns: {cols_to_drop}")

        for col, fill in self.fill_values.items():
            if col in df.columns:
                df[col] = df[col].fillna(fill)

        for col, dtype in self.cast_map.items():
            if col in df.columns:
                try:
                    df[col] = df[col].astype(dtype)
                except (ValueError, TypeError) as exc:
                    logger.warning(f"DataCleaner: could not cast {col} to {dtype}: {exc}")

        logger.info(
            f"DataCleaner: {before:,} → {len(df):,} rows",
            extra={"before": before, "after": len(df)},
        )
        return df
