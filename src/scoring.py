from __future__ import annotations

import numpy as np
import pandas as pd


<<<<<<< HEAD
PROTECTION_REQUIRED_COLUMNS = {
    "currently_uninsured",
    "coverage_ratio",
    "responsibility_income_ratio",
    "emergency_visits",
    "inpatient_visits",
}


def _aligned_series(frame: pd.DataFrame, column: str, default: object = np.nan) -> pd.Series:
    """Return a column or an index-aligned default Series."""
    if column in frame.columns:
        return frame[column]
    return pd.Series(default, index=frame.index, name=column)


def _to_boolean(series: pd.Series, default: bool = False) -> pd.Series:
    """Safely parse booleans, including strings such as 'True' and 'False'."""
    true_values = {"true", "1", "yes", "y", "t"}
    false_values = {"false", "0", "no", "n", "f", "", "none", "nan"}

    def convert(value: object) -> bool:
        if pd.isna(value):
            return default
        if isinstance(value, (bool, np.bool_)):
            return bool(value)
        if isinstance(value, (int, float, np.integer, np.floating)):
            return bool(value)
        text = str(value).strip().lower()
        if text in true_values:
            return True
        if text in false_values:
            return False
        return default

    return series.map(convert).astype(bool)


def _to_number(series: pd.Series) -> pd.Series:
    """Convert to finite numeric values while preserving unknown values as NaN."""
    return pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan)


def calculate_health_support_score(customer: pd.DataFrame) -> pd.DataFrame:
    """Calculate only the health-support score for Member 3's health-only table."""
    result = customer.copy()
    health_flag_columns = [
        "diabetes_flag",
        "hypertension_flag",
        "heart_disease_flag",
        "kidney_disease_flag",
        "cancer_flag",
        "obesity_flag",
        "chronic_pain_flag",
    ]
    for column in health_flag_columns:
        result[column] = _to_boolean(_aligned_series(result, column, False))
=======
def calculate_scores(customer: pd.DataFrame) -> pd.DataFrame:
    """Calculate explainable protection and health-support scores from 0 to 100."""
    result = customer.copy()

    # Missing values are filled conservatively for this educational prototype.
    result["currently_uninsured"] = result.get("currently_uninsured", False).fillna(False).astype(bool)
    result["coverage_ratio"] = pd.to_numeric(result.get("coverage_ratio", 0), errors="coerce").fillna(0)
    result["responsibility_income_ratio"] = pd.to_numeric(
        result.get("responsibility_income_ratio", 0), errors="coerce"
    ).replace([np.inf, -np.inf], np.nan).fillna(0)
    result["emergency_visits"] = pd.to_numeric(result.get("emergency_visits", 0), errors="coerce").fillna(0)
    result["inpatient_visits"] = pd.to_numeric(result.get("inpatient_visits", 0), errors="coerce").fillna(0)

    protection = (
        result["currently_uninsured"].astype(int) * 40
        + (result["coverage_ratio"] < 0.60).astype(int) * 20
        + (result["responsibility_income_ratio"] >= 0.10).astype(int) * 20
        + (result["emergency_visits"] > 0).astype(int) * 10
        + (result["inpatient_visits"] > 0).astype(int) * 10
    )
    result["protection_gap_score"] = protection.clip(0, 100).astype(int)

    health_flag_columns = [
        "diabetes_flag", "hypertension_flag", "heart_disease_flag", "kidney_disease_flag",
        "cancer_flag", "obesity_flag", "chronic_pain_flag",
    ]
    for column in health_flag_columns:
        if column not in result:
            result[column] = False
        result[column] = result[column].fillna(False).astype(bool)
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0

    health = (
        result["diabetes_flag"].astype(int) * 20
        + result["hypertension_flag"].astype(int) * 15
        + result["heart_disease_flag"].astype(int) * 20
        + result["kidney_disease_flag"].astype(int) * 20
        + result["cancer_flag"].astype(int) * 20
        + result["obesity_flag"].astype(int) * 10
        + result["chronic_pain_flag"].astype(int) * 10
    )
    result["health_support_score"] = health.clip(0, 100).astype(int)
    return result


<<<<<<< HEAD
def calculate_scores(customer: pd.DataFrame) -> pd.DataFrame:
    """Calculate explainable protection and health-support scores from 0 to 100.

    Full protection scoring is intentionally restricted to the integrated table,
    because Member 3's standalone table does not contain payer and cost features.
    """
    missing = sorted(PROTECTION_REQUIRED_COLUMNS - set(customer.columns))
    if missing:
        raise ValueError(
            "Full scoring requires the integrated Member 1/2/3 table. "
            f"Missing columns: {missing}. Use calculate_health_support_score() "
            "inside the Member 3 notebook."
        )

    result = customer.copy()
    result["currently_uninsured"] = _to_boolean(result["currently_uninsured"])
    result["coverage_ratio"] = _to_number(result["coverage_ratio"])
    result["responsibility_income_ratio"] = _to_number(result["responsibility_income_ratio"])
    result["emergency_visits"] = _to_number(result["emergency_visits"]).fillna(0)
    result["inpatient_visits"] = _to_number(result["inpatient_visits"]).fillna(0)

    low_coverage = result["coverage_ratio"].notna() & (result["coverage_ratio"] < 0.60)
    high_income_burden = (
        result["responsibility_income_ratio"].notna()
        & (result["responsibility_income_ratio"] >= 0.10)
    )
    protection = (
        result["currently_uninsured"].astype(int) * 40
        + low_coverage.astype(int) * 20
        + high_income_burden.astype(int) * 20
        + (result["emergency_visits"] > 0).astype(int) * 10
        + (result["inpatient_visits"] > 0).astype(int) * 10
    )
    result["protection_gap_score"] = protection.clip(0, 100).astype(int)
    return calculate_health_support_score(result)


def _safe_number(row: pd.Series, column: str, default: float = np.nan) -> float:
    value = pd.to_numeric(pd.Series([row.get(column, default)]), errors="coerce").iloc[0]
    return float(value) if pd.notna(value) else float(default)


def _safe_bool(row: pd.Series, column: str, default: bool = False) -> bool:
    return bool(_to_boolean(pd.Series([row.get(column, default)]), default=default).iloc[0])


def assign_recommendation(row: pd.Series) -> tuple[str, str]:
    """Return one benefit segment and an explainable reason."""
    if not _safe_bool(row, "is_alive", True):
=======
def assign_recommendation(row: pd.Series) -> tuple[str, str]:
    """Return a benefit segment and an explainable reason."""
    if not bool(row.get("is_alive", True)):
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
        return (
            "Not eligible - deceased record",
            "The synthetic patient is not alive at the reference date and is excluded from active recommendations.",
        )

<<<<<<< HEAD
    if _safe_bool(row, "currently_uninsured", False):
=======
    if bool(row.get("currently_uninsured", False)):
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
        return (
            "Essential health protection",
            "No active insurance coverage was identified at the reference date.",
        )

<<<<<<< HEAD
    health_score = _safe_number(row, "health_support_score", 0)
    if health_score >= 35:
=======
    if int(row.get("health_support_score", 0)) >= 35:
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
        return (
            "Comprehensive cover plus chronic-care support",
            "Multiple health-support indicators suggest value from comprehensive protection and ongoing wellness support.",
        )

<<<<<<< HEAD
    protection_score = _safe_number(row, "protection_gap_score", 0)
    coverage_ratio = _safe_number(row, "coverage_ratio", np.nan)
    income_burden = _safe_number(row, "responsibility_income_ratio", np.nan)
    if (
        protection_score >= 30
        or (not np.isnan(coverage_ratio) and coverage_ratio < 0.60)
        or (not np.isnan(income_burden) and income_burden >= 0.10)
=======
    if (
        int(row.get("protection_gap_score", 0)) >= 30
        or float(row.get("coverage_ratio", 1)) < 0.60
        or float(row.get("responsibility_income_ratio", 0)) >= 0.10
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
    ):
        return (
            "Super top-up or hospital protection",
            "Historical coverage and out-of-pocket burden indicate a possible protection gap.",
        )

<<<<<<< HEAD
    wellness_visits = _safe_number(row, "wellness_visits", np.nan)
    obesity = _safe_bool(row, "obesity_flag", False)
    if (not np.isnan(wellness_visits) and wellness_visits == 0) or obesity:
=======
    if int(row.get("wellness_visits", 0)) == 0 or bool(row.get("obesity_flag", False)):
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
        return (
            "Preventive wellness benefits",
            "Preventive engagement could be improved through health checks and wellness services.",
        )

    return (
        "Maintain cover and loyalty benefits",
        "Current coverage and utilisation do not indicate a major protection gap under the prototype rules.",
    )


def add_recommendations(customer: pd.DataFrame) -> pd.DataFrame:
    """Append recommendation labels and reasons to a scored customer table."""
    result = customer.copy()
<<<<<<< HEAD
    if result.empty:
        result["recommended_benefit"] = pd.Series(dtype="object")
        result["recommendation_reason"] = pd.Series(dtype="object")
        return result
=======
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
    recommendations = result.apply(assign_recommendation, axis=1, result_type="expand")
    recommendations.columns = ["recommended_benefit", "recommendation_reason"]
    return pd.concat([result, recommendations], axis=1)
