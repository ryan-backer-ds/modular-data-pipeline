"""Data quality check functions."""

import logging
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)


def check_null_rate(
    df: pd.DataFrame, column: str, threshold: float = 0.05
) -> dict[str, Any]:
    """Check that a column's null rate is below the threshold.

    Args:
        df: DataFrame to check.
        column: Column name to inspect.
        threshold: Maximum acceptable null fraction (0–1).

    Returns:
        Dict with check name, status ("pass"/"fail"), and details.
    """
    if column not in df.columns:
        return {"check": "null_rate", "column": column, "status": "skip", "reason": "column missing"}

    rate = df[column].isna().mean()
    passed = rate <= threshold
    return {
        "check": "null_rate",
        "column": column,
        "null_rate": round(float(rate), 4),
        "threshold": threshold,
        "status": "pass" if passed else "fail",
    }


def check_no_duplicates(df: pd.DataFrame, subset: list[str] | None = None) -> dict[str, Any]:
    """Check that no duplicate rows exist on the given key columns.

    Args:
        df: DataFrame to check.
        subset: Columns to consider for duplicates; None means all columns.

    Returns:
        Dict with check name, status, and duplicate count.
    """
    dup_count = int(df.duplicated(subset=subset).sum())
    return {
        "check": "no_duplicates",
        "subset": subset,
        "duplicate_count": dup_count,
        "status": "pass" if dup_count == 0 else "fail",
    }


def check_row_count(
    df: pd.DataFrame, min_rows: int, max_rows: int | None = None
) -> dict[str, Any]:
    """Check that the row count falls within an expected range.

    Args:
        df: DataFrame to check.
        min_rows: Minimum acceptable row count.
        max_rows: Maximum acceptable row count; None means no upper bound.

    Returns:
        Dict with check name, actual count, and status.
    """
    count = len(df)
    passed = count >= min_rows and (max_rows is None or count <= max_rows)
    return {
        "check": "row_count",
        "row_count": count,
        "min_rows": min_rows,
        "max_rows": max_rows,
        "status": "pass" if passed else "fail",
    }


def check_value_range(
    df: pd.DataFrame,
    column: str,
    min_value: float | None = None,
    max_value: float | None = None,
) -> dict[str, Any]:
    """Check that all non-null values in a column fall within a range.

    Args:
        df: DataFrame to check.
        column: Numeric column name.
        min_value: Minimum acceptable value (inclusive).
        max_value: Maximum acceptable value (inclusive).

    Returns:
        Dict with check name, out-of-range count, and status.
    """
    if column not in df.columns:
        return {"check": "value_range", "column": column, "status": "skip", "reason": "column missing"}

    series = df[column].dropna()
    mask = pd.Series([True] * len(series), index=series.index)

    if min_value is not None:
        mask &= series >= min_value
    if max_value is not None:
        mask &= series <= max_value

    out_of_range = int((~mask).sum())
    return {
        "check": "value_range",
        "column": column,
        "min_value": min_value,
        "max_value": max_value,
        "out_of_range_count": out_of_range,
        "status": "pass" if out_of_range == 0 else "fail",
    }


def check_referential_integrity(
    df: pd.DataFrame,
    fk_column: str,
    reference_values: set,
) -> dict[str, Any]:
    """Check that all foreign-key values exist in the reference set.

    Args:
        df: DataFrame containing the foreign key.
        fk_column: Name of the foreign-key column.
        reference_values: Set of valid primary-key values.

    Returns:
        Dict with check name, orphan count, and status.
    """
    if fk_column not in df.columns:
        return {
            "check": "referential_integrity",
            "column": fk_column,
            "status": "skip",
            "reason": "column missing",
        }

    orphans = int((~df[fk_column].isin(reference_values)).sum())
    return {
        "check": "referential_integrity",
        "fk_column": fk_column,
        "orphan_count": orphans,
        "status": "pass" if orphans == 0 else "fail",
    }


def run_all_checks(df: pd.DataFrame, config: dict) -> list[dict[str, Any]]:
    """Run a suite of quality checks defined in a config dict.

    Args:
        df: DataFrame to check.
        config: Dict with optional keys:
            - null_checks: [{column, threshold}]
            - dedup_check: {subset}
            - row_count: {min_rows, max_rows}
            - range_checks: [{column, min_value, max_value}]

    Returns:
        List of check result dicts.
    """
    results: list[dict[str, Any]] = []

    for chk in config.get("null_checks", []):
        results.append(check_null_rate(df, chk["column"], chk.get("threshold", 0.05)))

    if "dedup_check" in config:
        results.append(check_no_duplicates(df, config["dedup_check"].get("subset")))

    if "row_count" in config:
        rc = config["row_count"]
        results.append(check_row_count(df, rc["min_rows"], rc.get("max_rows")))

    for chk in config.get("range_checks", []):
        results.append(
            check_value_range(df, chk["column"], chk.get("min_value"), chk.get("max_value"))
        )

    failed = sum(1 for r in results if r["status"] == "fail")
    logger.info(
        f"Quality checks: {len(results)} run, {failed} failed",
        extra={"total": len(results), "failed": failed},
    )
    return results
