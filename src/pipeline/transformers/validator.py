"""Pydantic schema validation transformer."""

import logging
from typing import Any

import pandas as pd
from pydantic import BaseModel, ValidationError

from pipeline.transformers.base import BaseTransformer

logger = logging.getLogger(__name__)


class SchemaValidator(BaseTransformer):
    """Validates each row against a Pydantic model, dropping invalid rows.

    Valid rows are returned as a DataFrame; invalid rows are logged with their
    validation errors.  This ensures downstream steps only see clean data.

    Args:
        model: Pydantic BaseModel subclass used for validation.
        drop_invalid: If True, invalid rows are excluded from output.
    """

    def __init__(self, model: type[BaseModel], drop_invalid: bool = True) -> None:
        self.model = model
        self.drop_invalid = drop_invalid

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate each row and return the clean subset.

        Args:
            df: Input DataFrame with rows to validate.

        Returns:
            DataFrame containing only rows that pass validation.
        """
        valid_records: list[dict[str, Any]] = []
        invalid_count = 0

        for idx, row in df.iterrows():
            record = row.where(row.notna(), None).to_dict()
            try:
                validated = self.model.model_validate(record)
                valid_records.append(validated.model_dump())
            except ValidationError as exc:
                invalid_count += 1
                logger.warning(
                    f"SchemaValidator: row {idx} failed validation",
                    extra={"row_index": idx, "errors": exc.errors()},
                )

        logger.info(
            f"SchemaValidator: {len(valid_records):,} valid, {invalid_count:,} rejected",
            extra={"valid": len(valid_records), "invalid": invalid_count},
        )

        if not valid_records:
            return pd.DataFrame(columns=df.columns)

        return pd.DataFrame(valid_records)
