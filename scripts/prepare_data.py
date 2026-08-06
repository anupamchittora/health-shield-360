from __future__ import annotations

import argparse
import shutil
import zipfile
from pathlib import Path

import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import EXPECTED_FILES, RAW_DATA_DIR


def prepare(source: Path) -> None:
    """Copy CSVs from a directory or extract them from a ZIP into data/raw."""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    if source.is_dir():
        candidates = list(source.rglob("*.csv"))
        for path in candidates:
            shutil.copy2(path, RAW_DATA_DIR / path.name)
    elif source.is_file() and source.suffix.lower() == ".zip":
        with zipfile.ZipFile(source) as archive:
            for member in archive.infolist():
                name = Path(member.filename).name
                if name.lower().endswith(".csv"):
                    with archive.open(member) as src, (RAW_DATA_DIR / name).open("wb") as dst:
                        shutil.copyfileobj(src, dst)
    else:
        raise ValueError("--source must be an extracted directory or a .zip file")

    present = {path.name for path in RAW_DATA_DIR.glob("*.csv")}
    missing = sorted(EXPECTED_FILES - present)
    unexpected = sorted(present - EXPECTED_FILES)
    if missing:
        raise RuntimeError(f"Data preparation finished, but required files are missing: {missing}")

    print(f"Prepared {len(present)} CSV files in {RAW_DATA_DIR}")
    if unexpected:
        print(f"Additional CSV files found: {unexpected}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare Synthea CSV data for HealthShield 360")
    parser.add_argument("--source", type=Path, required=True, help="Path to the ZIP or extracted CSV directory")
    args = parser.parse_args()
    prepare(args.source.expanduser().resolve())


if __name__ == "__main__":
    main()
