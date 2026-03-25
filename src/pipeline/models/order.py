"""Pydantic schema for order records."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator

from pipeline.models.enums import OrderStatus


class Order(BaseModel):
    """Validated order record.

    Attributes:
        order_id: UUID string identifying the order.
        customer_id: Foreign key to customer.
        product_id: Foreign key to product.
        quantity: Number of units ordered; must be >= 1.
        unit_price: Price per unit at time of order.
        total_amount: Total charged (may differ from qty * unit_price).
        status: Current order status.
        order_date: Datetime the order was placed.
        shipping_address: Delivery address string.
    """

    model_config = {"str_strip_whitespace": True}

    order_id: str
    customer_id: str
    product_id: str
    quantity: int
    unit_price: float
    total_amount: float
    status: OrderStatus
    order_date: datetime
    shipping_address: Optional[str] = None

    @field_validator("quantity")
    @classmethod
    def quantity_must_be_positive(cls, v: int) -> int:
        """Ensure at least one unit is ordered."""
        if v < 1:
            raise ValueError(f"quantity must be >= 1, got {v}")
        return v

    @field_validator("unit_price", "total_amount")
    @classmethod
    def amount_must_be_non_negative(cls, v: float) -> float:
        """Reject negative monetary amounts."""
        if v < 0:
            raise ValueError(f"monetary amount must be non-negative, got {v}")
        return v
