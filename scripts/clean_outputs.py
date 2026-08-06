from __future__ import annotations

from pathlib import Path

import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import INTERIM_DATA_DIR, POWERBI_DATA_DIR, PROCESSED_DATA_DIR


if __name__ == "__main__":
    for directory in (INTERIM_DATA_DIR, PROCESSED_DATA_DIR, POWERBI_DATA_DIR):
        for path in directory.glob("*.csv"):
            path.unlink()
            print(f"Deleted {path}")
