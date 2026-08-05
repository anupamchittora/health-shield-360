from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.pipeline import run_pipeline


if __name__ == "__main__":
    customer = run_pipeline()
    print("Pipeline completed successfully.")
    print(f"Customer rows: {len(customer):,}")
    print("Recommendation distribution:")
    print(customer["recommended_benefit"].value_counts(dropna=False).to_string())
