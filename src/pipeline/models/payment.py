"""Pydantic schema for payment records."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from pipeline.models.enums import Currency, PaymentMethod, PaymentStatus


class Payment(BaseModel):
    """Validated payment record.

    Attributes:
        payment_id: UUID string identifying the payment.
        order_id: Foreign key to order.
        method: Payment method used.
        amount: Amount charged.
        currency: Currency code.
        paid_at: Timestamp of payment completion; None if unpaid.
        status: Current payment status.
    """

    model_config = {"str_strip_whitespace": True}

    payment_id: str
    order_id: str
    method: PaymentMethod
    amount: float
    currency: Currency
    paid_at: Optional[datetime] = None
    status: PaymentStatus
