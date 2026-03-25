"""Pydantic schema for customer records."""

from datetime import date
from typing import Optional

from pydantic import BaseModel, EmailStr, field_validator


class Customer(BaseModel):
    """Validated customer record.

    Attributes:
        customer_id: UUID string identifying the customer.
        first_name: Customer's first name.
        last_name: Customer's last name.
        email: Email address (must be valid format).
        phone: Optional phone number.
        country: Country name or ISO code.
        city: City of residence.
        signup_date: Date the account was created.
        is_active: Whether the account is currently active.
    """

    model_config = {"str_strip_whitespace": True}

    customer_id: str
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    country: str
    city: str
    signup_date: date
    is_active: bool

    @field_validator("email")
    @classmethod
    def email_must_contain_at(cls, v: str) -> str:
        """Ensure email contains an @ sign."""
        if "@" not in v:
            raise ValueError("Invalid email address")
        return v.lower()

    @field_validator("customer_id")
    @classmethod
    def id_must_not_be_empty(cls, v: str) -> str:
        """Ensure customer_id is non-empty."""
        if not v.strip():
            raise ValueError("customer_id must not be empty")
        return v
