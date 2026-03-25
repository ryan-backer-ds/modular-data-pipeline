"""Database extractor using SQLAlchemy."""

import logging

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from pipeline.core.exceptions import ExtractionError
from pipeline.extractors.base import BaseExtractor

logger = logging.getLogger(__name__)


class DatabaseExtractor(BaseExtractor):
    """Reads data from a database table or query.

    Args:
        engine: SQLAlchemy engine connected to the target database.
        query: SQL query string to execute.
        params: Optional bind parameters for the query.
    """

    def __init__(self, engine: Engine, query: str, params: dict | None = None) -> None:
        self.engine = engine
        self.query = query
        self.params = params or {}

    def extract(self) -> pd.DataFrame:
        """Execute the query and return results as a DataFrame.

        Returns:
            DataFrame with query results.

        Raises:
            ExtractionError: If the query fails.
        """
        try:
            with self.engine.connect() as conn:
                df = pd.read_sql(text(self.query), conn, params=self.params)
            logger.info(
                f"DatabaseExtractor: fetched {len(df):,} rows",
                extra={"rows": len(df)},
            )
            return df
        except Exception as exc:
            raise ExtractionError(f"Database extraction failed: {exc}") from exc
