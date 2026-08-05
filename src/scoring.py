from __future__ import annotations

import numpy as np
import pandas as pd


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


def assign_recommendation(row: pd.Series) -> tuple[str, str]:
    """Return a benefit segment and an explainable reason."""
    if not bool(row.get("is_alive", True)):
        return (
            "Not eligible - deceased record",
            "The synthetic patient is not alive at the reference date and is excluded from active recommendations.",
        )

    if bool(row.get("currently_uninsured", False)):
        return (
            "Essential health protection",
            "No active insurance coverage was identified at the reference date.",
        )

    if int(row.get("health_support_score", 0)) >= 35:
        return (
            "Comprehensive cover plus chronic-care support",
            "Multiple health-support indicators suggest value from comprehensive protection and ongoing wellness support.",
        )

    if (
        int(row.get("protection_gap_score", 0)) >= 30
        or float(row.get("coverage_ratio", 1)) < 0.60
        or float(row.get("responsibility_income_ratio", 0)) >= 0.10
    ):
        return (
            "Super top-up or hospital protection",
            "Historical coverage and out-of-pocket burden indicate a possible protection gap.",
        )

    if int(row.get("wellness_visits", 0)) == 0 or bool(row.get("obesity_flag", False)):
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
    recommendations = result.apply(assign_recommendation, axis=1, result_type="expand")
    recommendations.columns = ["recommended_benefit", "recommendation_reason"]
    return pd.concat([result, recommendations], axis=1)
