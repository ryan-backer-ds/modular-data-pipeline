"""Parquet file loader."""

import logging
from pathlib import Path

import pandas as pd

from pipeline.core.exceptions import LoadError
from pipeline.loaders.base import BaseLoader
from pipeline.utils.file_io import ensure_dir

logger = logging.getLogger(__name__)


class ParquetLoader(BaseLoader):
    """Writes a DataFrame to a Parquet file using PyArrow.

    Args:
        path: Destination file path (.parquet).
        compression: Parquet compression codec (snappy, gzip, none).
        **write_kwargs: Additional keyword arguments forwarded to DataFrame.to_parquet.
    """

    def __init__(
        self,
        path: str | Path,
        compression: str = "snappy",
        **write_kwargs,
    ) -> None:
        self.path = Path(path)
        self.compression = compression
        self.write_kwargs = write_kwargs

    def load(self, df: pd.DataFrame) -> int:
        """Write the DataFrame to a Parquet file.

        Args:
            df: DataFrame to write.

        Returns:
            Number of rows written.

        Raises:
            LoadError: If the file cannot be written.
        """
        try:
            ensure_dir(self.path.parent)
            df.to_parquet(
                self.path,
                compression=self.compression,
                index=False,
                **self.write_kwargs,
            )
            logger.info(
                f"ParquetLoader: wrote {len(df):,} rows to {self.path}",
                extra={"destination": str(self.path), "rows": len(df)},
            )
            return len(df)
        except Exception as exc:
            raise LoadError(f"Failed to write Parquet to {self.path}: {exc}") from exc
