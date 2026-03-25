"""Abstract base class for all data loaders."""

from abc import ABC, abstractmethod

import pandas as pd


class BaseLoader(ABC):
    """Interface that every loader must implement.

    A loader persists a DataFrame to some destination (file, database, cloud
    storage) and returns the number of rows written.
    """

    @abstractmethod
    def load(self, df: pd.DataFrame) -> int:
        """Persist the DataFrame to the target destination.

        Args:
            df: DataFrame to persist.

        Returns:
            Number of rows successfully written.

        Raises:
            LoadError: If the data cannot be written to the destination.
        """
