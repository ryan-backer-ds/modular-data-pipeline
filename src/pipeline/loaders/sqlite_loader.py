"""SQLite loader using SQLAlchemy."""

import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from pipeline.core.exceptions import LoadError
from pipeline.loaders.base import BaseLoader

logger = logging.getLogger(__name__)


class SqliteLoader(BaseLoader):
    """Loads a DataFrame into a SQLite database table.

    Args:
        db_path: Path to the SQLite database file.
        table_name: Target table name.
        if_exists: Behaviour when table exists — "append", "replace", or "fail".
        index: Whether to write the DataFrame index as a column.
    """

    def __init__(
        self,
        db_path: str | Path,
        table_name: str,
        if_exists: str = "append",
        index: bool = False,
    ) -> None:
        self.db_path = Path(db_path)
        self.table_name = table_name
        self.if_exists = if_exists
        self.index = index
        self._engine: Engine | None = None

    @property
    def engine(self) -> Engine:
        """Lazy-create the SQLAlchemy engine."""
        if self._engine is None:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._engine = create_engine(f"sqlite:///{self.db_path}")
        return self._engine

    def load(self, df: pd.DataFrame) -> int:
        """Insert the DataFrame into the SQLite table.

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
                if_exists=self.if_exists,
                index=self.index,
            )
            logger.info(
                f"SqliteLoader: wrote {len(df):,} rows to {self.db_path}::{self.table_name}",
                extra={
                    "db": str(self.db_path),
                    "table": self.table_name,
                    "rows": len(df),
                },
            )
            return len(df)
        except Exception as exc:
            raise LoadError(
                f"Failed to load into {self.table_name}: {exc}"
            ) from exc

    def row_count(self) -> int:
        """Return the current row count of the target table."""
        with self.engine.connect() as conn:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {self.table_name}"))
            return result.scalar() or 0
