"""Shared enumerations for the e-commerce data domain."""

from enum import Enum


class OrderStatus(str, Enum):
    """Possible states of an order."""

    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    RETURNED = "returned"


class PaymentMethod(str, Enum):
    """Accepted payment methods."""

    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    BANK_TRANSFER = "bank_transfer"
    CRYPTO = "crypto"


class PaymentStatus(str, Enum):
    """Possible states of a payment."""

    COMPLETED = "completed"
    PENDING = "pending"
    FAILED = "failed"
    REFUNDED = "refunded"


class Currency(str, Enum):
    """Supported currencies."""

    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"


class ProductCategory(str, Enum):
    """Product categories."""

    ELECTRONICS = "Electronics"
    CLOTHING = "Clothing"
    HOME = "Home"
    BOOKS = "Books"
    SPORTS = "Sports"
