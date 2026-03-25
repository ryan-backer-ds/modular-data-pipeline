"""Schema mapper transformer — rename columns, cast types, reorder."""

import logging

import pandas as pd

from pipeline.transformers.base import BaseTransformer

logger = logging.getLogger(__name__)


class SchemaMapper(BaseTransformer):
    """Renames, casts, and selects columns to match a target schema.

    Args:
        rename_map: Dict of {old_name: new_name} for column renames.
        cast_map: Dict of {column: dtype} applied after renaming.
        select_columns: If provided, output only these columns (in order).
    """

    def __init__(
        self,
        rename_map: dict[str, str] | None = None,
        cast_map: dict[str, str] | None = None,
        select_columns: list[str] | None = None,
    ) -> None:
        self.rename_map = rename_map or {}
        self.cast_map = cast_map or {}
        self.select_columns = select_columns

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply schema mapping to the DataFrame.

        Args:
            df: Input DataFrame.

        Returns:
            DataFrame with renamed, cast, and/or selected columns.
        """
        df = df.copy()

        if self.rename_map:
            df = df.rename(columns=self.rename_map)
            logger.debug(f"SchemaMapper: renamed columns {list(self.rename_map.values())}")

        for col, dtype in self.cast_map.items():
            if col in df.columns:
                try:
                    df[col] = df[col].astype(dtype)
                except (ValueError, TypeError) as exc:
                    logger.warning(f"SchemaMapper: cast {col}→{dtype} failed: {exc}")

        if self.select_columns:
            present = [c for c in self.select_columns if c in df.columns]
            missing = [c for c in self.select_columns if c not in df.columns]
            if missing:
                logger.warning(f"SchemaMapper: missing columns skipped: {missing}")
            df = df[present]

        logger.info(
            f"SchemaMapper: output {len(df):,} rows × {len(df.columns)} cols",
            extra={"rows": len(df), "columns": list(df.columns)},
        )
        return df
