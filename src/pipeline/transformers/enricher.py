"""Enrichment transformer — adds derived columns to the DataFrame."""

import logging

import pandas as pd

from pipeline.transformers.base import BaseTransformer

logger = logging.getLogger(__name__)


class OrderEnricher(BaseTransformer):
    """Adds derived columns to an orders DataFrame.

    Derived columns:
      - revenue_match: bool — whether total_amount ≈ quantity * unit_price
      - order_month: str — year-month label, e.g. "2023-07"
      - price_category: str — "low" / "medium" / "high" based on unit_price
    """

    PRICE_BINS = [0, 50, 500, float("inf")]
    PRICE_LABELS = ["low", "medium", "high"]

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Enrich the orders DataFrame.

        Args:
            df: Orders DataFrame; must contain total_amount, quantity,
                unit_price, and order_date columns.

        Returns:
            DataFrame with additional derived columns.
        """
        df = df.copy()

        if {"total_amount", "quantity", "unit_price"}.issubset(df.columns):
            expected = df["quantity"] * df["unit_price"]
            df["revenue_match"] = (df["total_amount"] - expected).abs() < 0.01

        if "order_date" in df.columns:
            order_date = pd.to_datetime(df["order_date"], errors="coerce")
            df["order_month"] = order_date.dt.to_period("M").astype(str)

        if "unit_price" in df.columns:
            df["price_category"] = pd.cut(
                df["unit_price"].clip(lower=0),
                bins=self.PRICE_BINS,
                labels=self.PRICE_LABELS,
                right=False,
            ).astype(str)

        logger.info(
            f"OrderEnricher: enriched {len(df):,} rows",
            extra={"rows": len(df)},
        )
        return df


class CustomerEnricher(BaseTransformer):
    """Adds derived columns to a customers DataFrame.

    Derived columns:
      - signup_year: int
      - country_normalized: lowercase stripped country string
    """

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Enrich the customers DataFrame.

        Args:
            df: Customers DataFrame.

        Returns:
            DataFrame with additional derived columns.
        """
        df = df.copy()

        if "signup_date" in df.columns:
            signup = pd.to_datetime(df["signup_date"], errors="coerce")
            df["signup_year"] = signup.dt.year.astype("Int64")

        if "country" in df.columns:
            df["country_normalized"] = df["country"].str.strip().str.lower()

        logger.info(
            f"CustomerEnricher: enriched {len(df):,} rows",
            extra={"rows": len(df)},
        )
        return df
