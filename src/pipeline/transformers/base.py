"""Abstract base class for all data transformers."""

from abc import ABC, abstractmethod

import pandas as pd


class BaseTransformer(ABC):
    """Interface that every transformer must implement.

    A transformer takes a DataFrame, applies some mutation (cleaning,
    validation, enrichment, etc.) and returns a new (or modified) DataFrame.
    """

    @abstractmethod
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply a transformation to the input DataFrame.

        Args:
            df: Input DataFrame to transform.

        Returns:
            Transformed DataFrame.

        Raises:
            TransformationError: If the transformation cannot be applied.
        """
