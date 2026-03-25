"""PostgreSQL loader using SQLAlchemy."""

import logging

import pandas as pd
from sqlalchemy.engine import Engine

from pipeline.core.exceptions import LoadError
from pipeline.loaders.base import BaseLoader

logger = logging.getLogger(__name__)


class PostgresLoader(BaseLoader):
    """Loads a DataFrame into a PostgreSQL table.

    Args:
        engine: SQLAlchemy engine connected to a PostgreSQL database.
        table_name: Target table name.
        schema: Database schema (default "public").
        if_exists: Behaviour when table exists — "append", "replace", or "fail".
        index: Whether to write the DataFrame index as a column.
        chunksize: Number of rows per INSERT batch.
    """

    def __init__(
        self,
        engine: Engine,
        table_name: str,
        schema: str = "public",
        if_exists: str = "append",
        index: bool = False,
        chunksize: int = 1000,
    ) -> None:
        self.engine = engine
        self.table_name = table_name
        self.schema = schema
        self.if_exists = if_exists
        self.index = index
        self.chunksize = chunksize

    def load(self, df: pd.DataFrame) -> int:
        """Insert the DataFrame into the PostgreSQL table.

        Args:
            df: DataFrame to insert.

        Returns:
            Number of rows written.

        Raises:
            LoadError: If the insert fails.
        """
        try:
            df.to_sql(
                self.table_name,
                self.engine,
                schema=self.schema,
                if_exists=self.if_exists,
                index=self.index,
                chunksize=self.chunksize,
                method="multi",
            )
            logger.info(
                f"PostgresLoader: wrote {len(df):,} rows to {self.schema}.{self.table_name}",
                extra={"table": self.table_name, "rows": len(df)},
            )
            return len(df)
        except Exception as exc:
            raise LoadError(
                f"Failed to load into {self.schema}.{self.table_name}: {exc}"
            ) from exc
