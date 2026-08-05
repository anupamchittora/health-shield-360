from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _resolve_dir(env_name: str, default_relative: str) -> Path:
    """Resolve a configured data directory relative to the project root."""
    configured = Path(os.getenv(env_name, default_relative))
    return configured if configured.is_absolute() else PROJECT_ROOT / configured


RAW_DATA_DIR = _resolve_dir("HEALTHSHIELD_RAW_DATA_DIR", "data/raw")
INTERIM_DATA_DIR = _resolve_dir("HEALTHSHIELD_INTERIM_DATA_DIR", "data/interim")
PROCESSED_DATA_DIR = _resolve_dir("HEALTHSHIELD_PROCESSED_DATA_DIR", "data/processed")
POWERBI_DATA_DIR = _resolve_dir("HEALTHSHIELD_POWERBI_DATA_DIR", "data/powerbi")
REPORTS_DIR = PROJECT_ROOT / "reports"

EXPECTED_FILES = {
    "allergies.csv",
    "careplans.csv",
    "claims.csv",
    "claims_transactions.csv",
    "conditions.csv",
    "devices.csv",
    "encounters.csv",
    "imaging_studies.csv",
    "immunizations.csv",
    "medications.csv",
    "observations.csv",
    "organizations.csv",
    "patients.csv",
    "payer_transitions.csv",
    "payers.csv",
    "procedures.csv",
    "providers.csv",
    "supplies.csv",
}

for directory in (RAW_DATA_DIR, INTERIM_DATA_DIR, PROCESSED_DATA_DIR, POWERBI_DATA_DIR, REPORTS_DIR):
    directory.mkdir(parents=True, exist_ok=True)
