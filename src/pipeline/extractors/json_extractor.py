"""JSON file extractor."""

import logging
from pathlib import Path

import pandas as pd

from pipeline.core.exceptions import ExtractionError
from pipeline.extractors.base import BaseExtractor

logger = logging.getLogger(__name__)


class JsonExtractor(BaseExtractor):
    """Reads a JSON file from disk and returns it as a DataFrame.

    Supports both JSON arrays (list of records) and newline-delimited JSON.

    Args:
        path: Path to the JSON file to read.
        orient: pandas orient parameter (default "records").
        lines: If True, read as newline-delimited JSON.
        **read_kwargs: Additional keyword arguments forwarded to pd.read_json.
    """

    def __init__(
        self,
        path: str | Path,
        orient: str = "records",
        lines: bool = False,
        **read_kwargs,
    ) -> None:
        self.path = Path(path)
        self.orient = orient
        self.lines = lines
        self.read_kwargs = read_kwargs

    def extract(self) -> pd.DataFrame:
        """Read the JSON file.

        Returns:
            DataFrame with the parsed JSON records.

        Raises:
            ExtractionError: If the file does not exist or cannot be parsed.
        """
        if not self.path.exists():
            raise ExtractionError(f"JSON file not found: {self.path}")

        try:
            df = pd.read_json(
                self.path,
                orient=self.orient,
                lines=self.lines,
                **self.read_kwargs,
            )
            logger.info(
                f"JsonExtractor: read {len(df):,} rows from {self.path}",
                extra={"source": str(self.path), "rows": len(df)},
            )
            return df
        except Exception as exc:
            raise ExtractionError(f"Failed to read JSON {self.path}: {exc}") from exc
