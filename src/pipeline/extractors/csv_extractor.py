"""CSV file extractor."""

import logging
from pathlib import Path

import pandas as pd

from pipeline.core.exceptions import ExtractionError
from pipeline.extractors.base import BaseExtractor

logger = logging.getLogger(__name__)


class CsvExtractor(BaseExtractor):
    """Reads a CSV file from disk and returns it as a DataFrame.

    Args:
        path: Path to the CSV file to read.
        **read_kwargs: Additional keyword arguments forwarded to pd.read_csv.
    """

    def __init__(self, path: str | Path, **read_kwargs) -> None:
        self.path = Path(path)
        self.read_kwargs = read_kwargs

    def extract(self) -> pd.DataFrame:
        """Read the CSV file.

        Returns:
            DataFrame with the contents of the CSV file.

        Raises:
            ExtractionError: If the file does not exist or cannot be parsed.
        """
        if not self.path.exists():
            raise ExtractionError(f"CSV file not found: {self.path}")

        try:
            df = pd.read_csv(self.path, **self.read_kwargs)
            logger.info(
                f"CsvExtractor: read {len(df):,} rows from {self.path}",
                extra={"source": str(self.path), "rows": len(df)},
            )
            return df
        except Exception as exc:
            raise ExtractionError(f"Failed to read CSV {self.path}: {exc}") from exc
