from __future__ import annotations

from collections.abc import Mapping

import pandas as pd


def profile_dataframe(df: pd.DataFrame, table_name: str) -> pd.DataFrame:
    """Return a column-level data-quality profile."""
    rows: list[dict[str, object]] = []
    for column in df.columns:
        series = df[column]
        rows.append(
            {
                "table": table_name,
                "column": column,
                "dtype": str(series.dtype),
                "row_count": len(df),
                "null_count": int(series.isna().sum()),
                "null_pct": round(float(series.isna().mean() * 100), 2),
                "unique_count": int(series.nunique(dropna=True)),
            }
        )
    return pd.DataFrame(rows)


def duplicate_summary(df: pd.DataFrame, subset: list[str] | None = None) -> dict[str, object]:
    """Summarise full-row or business-key duplicates."""
    duplicate_mask = df.duplicated(subset=subset, keep=False)
    return {
        "rows": len(df),
        "duplicate_rows": int(duplicate_mask.sum()),
        "duplicate_groups": int(df.loc[duplicate_mask].groupby(subset, dropna=False).ngroups)
        if subset and duplicate_mask.any()
        else int(df.duplicated(keep="first").sum()),
        "subset": subset or "all columns",
    }


def validate_foreign_key(
    child: pd.DataFrame,
    child_key: str,
    parent: pd.DataFrame,
    parent_key: str,
    *,
    allow_null: bool = True,
) -> dict[str, object]:
    """Report orphan foreign keys without modifying either table."""
    candidate = child[child_key]
    if allow_null:
        candidate = candidate.dropna()
    orphan_mask = ~candidate.isin(parent[parent_key].dropna())
    return {
        "child_key": child_key,
        "parent_key": parent_key,
        "checked_values": int(len(candidate)),
        "orphan_rows": int(orphan_mask.sum()),
        "orphan_examples": candidate.loc[orphan_mask].astype(str).drop_duplicates().head(10).tolist(),
    }


def validate_unique_key(df: pd.DataFrame, key: str | list[str], table_name: str) -> None:
    """Fail fast if an expected primary key is null or duplicated."""
    keys = [key] if isinstance(key, str) else key
    if df[keys].isna().any(axis=None):
        raise ValueError(f"{table_name} key {keys} contains null values")
    duplicate_count = int(df.duplicated(subset=keys).sum())
    if duplicate_count:
        raise ValueError(f"{table_name} key {keys} has {duplicate_count} duplicate rows")


def inventory_tables(tables: Mapping[str, pd.DataFrame]) -> pd.DataFrame:
    """Create one table-level inventory across loaded DataFrames."""
    return pd.DataFrame(
        [
            {
                "table": name,
                "rows": len(df),
                "columns": len(df.columns),
                "duplicate_rows": int(df.duplicated().sum()),
                "fully_null_columns": ", ".join(df.columns[df.isna().all()].tolist()),
            }
            for name, df in sorted(tables.items())
        ]
    )
