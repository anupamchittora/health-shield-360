from __future__ import annotations

import gc
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.config import RAW_DATA_DIR, REPORTS_DIR
from src.io_utils import write_csv


def main() -> None:
    """Regenerate source inventory and sampled schema reports for the current data."""
    inventory_rows: list[dict[str, object]] = []
    schema_rows: list[dict[str, object]] = []

    for path in sorted(RAW_DATA_DIR.glob("*.csv")):
        frame = pd.read_csv(path, low_memory=False)
        fully_null = [column for column in frame.columns if frame[column].isna().all()]
        inventory_rows.append(
            {
                "file_name": path.name,
                "row_count": len(frame),
                "column_count": len(frame.columns),
                "duplicate_rows": int(frame.duplicated().sum()),
                "fully_null_columns": ", ".join(fully_null),
                "memory_mb": round(frame.memory_usage(deep=True).sum() / 1024**2, 3),
            }
        )

        sample = frame.head(100_000)
        table_name = path.stem
        for column in sample.columns:
            schema_rows.append(
                {
                    "table": table_name,
                    "column": column,
                    "sample_dtype": str(sample[column].dtype),
                    "sample_non_null_count": int(sample[column].notna().sum()),
                    "sample_unique_count": int(sample[column].nunique(dropna=True)),
                }
            )
        del frame, sample
        gc.collect()

    write_csv(pd.DataFrame(inventory_rows), REPORTS_DIR / "initial_data_inventory.csv")
    write_csv(pd.DataFrame(schema_rows), REPORTS_DIR / "source_schema_snapshot.csv")
    print(f"Generated reports for {len(inventory_rows)} source files.")


if __name__ == "__main__":
    main()
