import numpy as np
import pandas as pd
import pytest

from src.scoring import (
    add_recommendations,
    calculate_health_support_score,
    calculate_scores,
)


def test_uninsured_customer_receives_essential_cover() -> None:
    frame = pd.DataFrame(
        {
            "currently_uninsured": [True],
            "coverage_ratio": [0.0],
            "responsibility_income_ratio": [0.20],
            "emergency_visits": [1],
            "inpatient_visits": [0],
            "wellness_visits": [0],
        }
    )
    result = add_recommendations(calculate_scores(frame))
    assert result.loc[0, "recommended_benefit"] == "Essential health protection"
    assert 0 <= result.loc[0, "protection_gap_score"] <= 100


def test_high_health_support_receives_chronic_care_bundle() -> None:
    frame = pd.DataFrame(
        {
            "currently_uninsured": [False],
            "coverage_ratio": [0.90],
            "responsibility_income_ratio": [0.01],
            "emergency_visits": [0],
            "inpatient_visits": [0],
            "wellness_visits": [1],
            "diabetes_flag": [True],
            "hypertension_flag": [True],
        }
    )
    result = add_recommendations(calculate_scores(frame))
    assert result.loc[0, "health_support_score"] == 35
    assert result.loc[0, "recommended_benefit"] == "Comprehensive cover plus chronic-care support"


def test_score_is_capped_at_100() -> None:
    frame = pd.DataFrame(
        {
            "currently_uninsured": [True],
            "coverage_ratio": [0.0],
            "responsibility_income_ratio": [1.0],
            "emergency_visits": [10],
            "inpatient_visits": [10],
            "diabetes_flag": [True],
            "hypertension_flag": [True],
            "heart_disease_flag": [True],
            "kidney_disease_flag": [True],
            "cancer_flag": [True],
            "obesity_flag": [True],
            "chronic_pain_flag": [True],
        }
    )
    result = calculate_scores(frame)
    assert result.loc[0, "protection_gap_score"] == 100
    assert result.loc[0, "health_support_score"] == 100


def test_text_false_is_not_treated_as_true() -> None:
    frame = pd.DataFrame(
        {
            "currently_uninsured": ["False"],
            "coverage_ratio": [0.90],
            "responsibility_income_ratio": [np.nan],
            "emergency_visits": [0],
            "inpatient_visits": [0],
        }
    )
    result = calculate_scores(frame)
    assert result.loc[0, "currently_uninsured"] == False  # noqa: E712
    assert result.loc[0, "protection_gap_score"] == 0


def test_unknown_income_does_not_create_income_burden_points() -> None:
    frame = pd.DataFrame(
        {
            "currently_uninsured": [False],
            "coverage_ratio": [0.90],
            "responsibility_income_ratio": [np.nan],
            "emergency_visits": [0],
            "inpatient_visits": [0],
        }
    )
    result = calculate_scores(frame)
    assert result.loc[0, "protection_gap_score"] == 0


def test_member3_health_only_scoring() -> None:
    frame = pd.DataFrame({"diabetes_flag": [True], "obesity_flag": [True]})
    result = calculate_health_support_score(frame)
    assert result.loc[0, "health_support_score"] == 30


def test_full_scoring_requires_integrated_columns() -> None:
    with pytest.raises(ValueError, match="integrated"):
        calculate_scores(pd.DataFrame({"diabetes_flag": [True]}))
