"""Abstract base class for all data extractors."""

from abc import ABC, abstractmethod

import pandas as pd


class BaseExtractor(ABC):
    """Interface that every extractor must implement.

    Subclasses read data from a source (file, database, API) and return it
    as a pandas DataFrame so the rest of the pipeline can work uniformly.
    """

    @abstractmethod
    def extract(self) -> pd.DataFrame:
        """Read data from the source and return a DataFrame.

        Returns:
            DataFrame containing the raw extracted data.

        Raises:
            ExtractionError: If the source cannot be read.
        """
