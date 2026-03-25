"""Data profiling utilities — row counts, null rates, type summaries."""

import logging
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)


def profile_dataframe(df: pd.DataFrame, name: str = "dataframe") -> dict[str, Any]:
    """Generate a basic profile of a DataFrame.

    Args:
        df: DataFrame to profile.
        name: Human-readable label for logging.

    Returns:
        Dict with row_count, column_count, null_rates, dtypes, and
        numeric summary statistics.
    """
    if df.empty:
        logger.warning(f"Profiling empty DataFrame: {name}")
        return {"name": name, "row_count": 0, "column_count": 0}

    null_rates = {
        col: round(df[col].isna().mean() * 100, 2) for col in df.columns
    }
    dtypes = {col: str(dtype) for col, dtype in df.dtypes.items()}

    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    numeric_summary: dict[str, Any] = {}
    for col in numeric_cols:
        numeric_summary[col] = {
            "min": float(df[col].min()),
            "max": float(df[col].max()),
            "mean": round(float(df[col].mean()), 4),
            "null_pct": null_rates[col],
        }

    profile = {
        "name": name,
        "row_count": len(df),
        "column_count": len(df.columns),
        "columns": list(df.columns),
        "null_rates": null_rates,
        "dtypes": dtypes,
        "numeric_summary": numeric_summary,
    }

    logger.info(
        f"Profile [{name}]: {len(df):,} rows, {len(df.columns)} cols",
        extra={"profile": profile},
    )
    return profile
