from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.config import EXPECTED_FILES, RAW_DATA_DIR


def main() -> int:
    present = {path.name for path in RAW_DATA_DIR.glob("*.csv")}
    missing = sorted(EXPECTED_FILES - present)
    if missing:
        print("Setup incomplete. Missing CSV files:")
        for file_name in missing:
            print(f"  - {file_name}")
        print("Run: python scripts/prepare_data.py --source <zip-or-directory>")
        return 1

    print(f"All {len(EXPECTED_FILES)} expected CSV files are present.")
    for file_name in sorted(EXPECTED_FILES):
        path = RAW_DATA_DIR / file_name
        row_count = sum(1 for _ in path.open("r", encoding="utf-8", errors="ignore")) - 1
        print(f"  {file_name:28s} {row_count:>8,} rows")

    patients = pd.read_csv(RAW_DATA_DIR / "patients.csv", usecols=["Id"], dtype={"Id": "string"})
    if patients["Id"].duplicated().any():
        print("ERROR: patients.Id is not unique")
        return 1
    print("patients.Id uniqueness check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
