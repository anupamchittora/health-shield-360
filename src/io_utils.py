from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd


def require_columns(df: pd.DataFrame, required: Iterable[str], table_name: str) -> None:
    """Raise a clear error when a source table is missing required columns."""
    missing = sorted(set(required) - set(df.columns))
    if missing:
        raise ValueError(f"{table_name} is missing required columns: {missing}")


def read_csv_table(
    data_dir: Path,
    file_name: str,
    *,
    usecols: list[str] | None = None,
    dtype: dict[str, str] | None = None,
    parse_dates: list[str] | None = None,
) -> pd.DataFrame:
    """Read one CSV with consistent errors and optional schema controls."""
    path = data_dir / file_name
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Run scripts/prepare_data.py or copy the Synthea CSVs into data/raw."
        )

    # [GENAI-SUGGESTED] Copilot can help draft dtype/usecols maps for large CSVs.
    # [HUMAN-REVIEWED] Keep identifiers as strings to prevent accidental numeric coercion.
    return pd.read_csv(
        path,
        usecols=usecols,
        dtype=dtype,
        parse_dates=parse_dates,
        low_memory=False,
    )


def write_csv(df: pd.DataFrame, path: Path) -> None:
    """Write a CSV after creating its parent directory."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
