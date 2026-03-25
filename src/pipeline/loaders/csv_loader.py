"""CSV file loader."""

import logging
from pathlib import Path

import pandas as pd

from pipeline.core.exceptions import LoadError
from pipeline.loaders.base import BaseLoader
from pipeline.utils.file_io import ensure_dir

logger = logging.getLogger(__name__)


class CsvLoader(BaseLoader):
    """Writes a DataFrame to a CSV file.

    Args:
        path: Destination file path.
        index: Whether to write the DataFrame index.
        **write_kwargs: Additional keyword arguments forwarded to DataFrame.to_csv.
    """

    def __init__(self, path: str | Path, index: bool = False, **write_kwargs) -> None:
        self.path = Path(path)
        self.index = index
        self.write_kwargs = write_kwargs

    def load(self, df: pd.DataFrame) -> int:
        """Write the DataFrame to a CSV file.

        Args:
            df: DataFrame to write.

        Returns:
            Number of rows written.

        Raises:
            LoadError: If the file cannot be written.
        """
        try:
            ensure_dir(self.path.parent)
            df.to_csv(self.path, index=self.index, **self.write_kwargs)
            logger.info(
                f"CsvLoader: wrote {len(df):,} rows to {self.path}",
                extra={"destination": str(self.path), "rows": len(df)},
            )
            return len(df)
        except Exception as exc:
            raise LoadError(f"Failed to write CSV to {self.path}: {exc}") from exc
