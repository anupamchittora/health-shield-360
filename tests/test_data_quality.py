import pandas as pd
import pytest

from src.data_quality import validate_foreign_key, validate_unique_key
from src.io_utils import require_columns


def test_require_columns_reports_missing_column() -> None:
    frame = pd.DataFrame({"Id": [1]})
    with pytest.raises(ValueError, match="NAME"):
        require_columns(frame, ["Id", "NAME"], "example")


def test_validate_unique_key_accepts_unique_values() -> None:
    frame = pd.DataFrame({"Id": ["a", "b"]})
    validate_unique_key(frame, "Id", "example")


def test_validate_foreign_key_detects_orphan() -> None:
    child = pd.DataFrame({"PATIENT": ["a", "missing"]})
    parent = pd.DataFrame({"Id": ["a", "b"]})
    result = validate_foreign_key(child, "PATIENT", parent, "Id")
    assert result["orphan_rows"] == 1
    assert result["orphan_examples"] == ["missing"]
