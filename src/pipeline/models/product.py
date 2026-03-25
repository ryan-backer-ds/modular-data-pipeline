"""Pydantic schema for product records."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator

from pipeline.models.enums import ProductCategory


class Product(BaseModel):
    """Validated product record.

    Attributes:
        product_id: UUID string identifying the product.
        sku: Stock-keeping unit code.
        name: Human-readable product name.
        category: Product category enum value.
        price: Unit price in USD; must be positive.
        weight_kg: Weight in kilograms.
        created_at: Datetime the product was added to the catalog.
    """

    model_config = {"str_strip_whitespace": True}

    product_id: str
    sku: str
    name: str
    category: ProductCategory
    price: float
    weight_kg: Optional[float] = None
    created_at: datetime

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v: float) -> float:
        """Reject negative prices."""
        if v < 0:
            raise ValueError(f"price must be positive, got {v}")
        return v

    @field_validator("weight_kg")
    @classmethod
    def weight_must_be_positive(cls, v: Optional[float]) -> Optional[float]:
        """Reject negative weights."""
        if v is not None and v < 0:
            raise ValueError(f"weight_kg must be positive, got {v}")
        return v
