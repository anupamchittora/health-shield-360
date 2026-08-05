from __future__ import annotations

import numpy as np
import pandas as pd

from src.io_utils import require_columns


def _to_naive_datetime(series: pd.Series) -> pd.Series:
    """Parse mixed date/time text as UTC and return timezone-naive timestamps."""
    return pd.to_datetime(series, errors="coerce", utc=True).dt.tz_convert(None)


def build_patient_features(patients: pd.DataFrame, reference_date: pd.Timestamp) -> pd.DataFrame:
    """Create the one-row-per-patient demographic base."""
    required = ["Id", "BIRTHDATE", "DEATHDATE", "GENDER", "INCOME", "CITY", "STATE"]
    require_columns(patients, required, "patients")

    result = patients[required].copy()
    result["BIRTHDATE"] = _to_naive_datetime(result["BIRTHDATE"])
    result["DEATHDATE"] = _to_naive_datetime(result["DEATHDATE"])

    # [GENAI-SUGGESTED] Initial age calculation was drafted with AI assistance.
    # [HUMAN-REVIEWED] It uses completed years, handles future birthdays and preserves deceased records.
    effective_date = result["DEATHDATE"].fillna(reference_date)
    result["age"] = (
        effective_date.dt.year
        - result["BIRTHDATE"].dt.year
        - (
            (effective_date.dt.month < result["BIRTHDATE"].dt.month)
            | (
                (effective_date.dt.month == result["BIRTHDATE"].dt.month)
                & (effective_date.dt.day < result["BIRTHDATE"].dt.day)
            )
        ).astype("int")
    )
    result["is_alive"] = result["DEATHDATE"].isna()
    result = result.rename(
        columns={
            "Id": "patient_id",
            "GENDER": "gender",
            "INCOME": "income",
            "CITY": "city",
            "STATE": "state",
        }
    )
    return result[["patient_id", "age", "is_alive", "gender", "income", "city", "state"]]


def build_current_payer_features(
    payer_transitions: pd.DataFrame,
    payers: pd.DataFrame,
    reference_date: pd.Timestamp,
) -> pd.DataFrame:
    """Select each patient's latest known policy period and summarise payer history."""
    require_columns(
        payer_transitions,
        ["PATIENT", "START_DATE", "END_DATE", "PAYER", "PLAN_OWNERSHIP"],
        "payer_transitions",
    )
    require_columns(payers, ["Id", "NAME"], "payers")

    transitions = payer_transitions.copy()
    transitions["START_DATE"] = _to_naive_datetime(transitions["START_DATE"])
    transitions["END_DATE"] = _to_naive_datetime(transitions["END_DATE"])

    # Synthea patients can have different final activity dates. Selecting only policies
    # active on one global maximum date incorrectly classifies most patients as uninsured.
    # The latest known transition is therefore used as the patient's current analytical state.
    latest = (
        transitions.sort_values(["PATIENT", "START_DATE", "END_DATE"])
        .drop_duplicates(subset=["PATIENT"], keep="last")
        .copy()
    )

    payer_lookup = payers[["Id", "NAME"]].rename(
        columns={"Id": "current_payer_id", "NAME": "current_payer_name"}
    )
    latest = latest.rename(
        columns={
            "PATIENT": "patient_id",
            "PAYER": "current_payer_id",
            "PLAN_OWNERSHIP": "plan_ownership",
            "START_DATE": "policy_start_date",
            "END_DATE": "policy_end_date",
        }
    )
    latest = latest.merge(payer_lookup, on="current_payer_id", how="left", validate="many_to_one")

    no_insurance_ids = set(
        payers.loc[payers["NAME"].fillna("").str.upper().eq("NO_INSURANCE"), "Id"].astype(str)
    )
    history = (
        transitions.groupby("PATIENT", as_index=False)
        .agg(
            payer_change_count=("PAYER", "nunique"),
            insurance_period_count=("PAYER", "size"),
            historical_uninsured_periods=(
                "PAYER",
                lambda s: int(s.astype(str).isin(no_insurance_ids).sum()),
            ),
        )
        .rename(columns={"PATIENT": "patient_id"})
    )

    result = latest[
        [
            "patient_id",
            "current_payer_id",
            "current_payer_name",
            "plan_ownership",
            "policy_start_date",
            "policy_end_date",
        ]
    ].merge(history, on="patient_id", how="outer", validate="one_to_one")

    payer_text = result["current_payer_name"].fillna("").str.upper()
    result["currently_uninsured"] = result["current_payer_id"].isna() | payer_text.eq("NO_INSURANCE")
    result["days_to_policy_end"] = (
        _to_naive_datetime(result["policy_end_date"]) - reference_date
    ).dt.days
    result["renewal_due_90_days"] = result["days_to_policy_end"].between(0, 90, inclusive="both")
    return result


def build_encounter_features(encounters: pd.DataFrame) -> pd.DataFrame:
    """Aggregate encounter cost and utilisation to one row per patient."""
    required = [
        "Id", "PATIENT", "START", "ENCOUNTERCLASS", "TOTAL_CLAIM_COST", "PAYER_COVERAGE"
    ]
    require_columns(encounters, required, "encounters")

    frame = encounters[required].copy()
    frame["START"] = _to_naive_datetime(frame["START"])
    frame["TOTAL_CLAIM_COST"] = pd.to_numeric(frame["TOTAL_CLAIM_COST"], errors="coerce").fillna(0)
    frame["PAYER_COVERAGE"] = pd.to_numeric(frame["PAYER_COVERAGE"], errors="coerce").fillna(0)
    frame["patient_responsibility"] = (
        frame["TOTAL_CLAIM_COST"] - frame["PAYER_COVERAGE"]
    ).clip(lower=0)
    encounter_class = frame["ENCOUNTERCLASS"].fillna("").str.lower()
    frame["is_emergency"] = encounter_class.eq("emergency")
    frame["is_inpatient"] = encounter_class.eq("inpatient")
    frame["is_wellness"] = encounter_class.eq("wellness")

    # [GENAI-SUGGESTED] Copilot proposed named aggregation for readability.
    # [HUMAN-VALIDATED] Confirmed output is exactly one row per patient and reconciles source totals.
    result = frame.groupby("PATIENT", as_index=False).agg(
        total_encounters=("Id", "nunique"),
        first_encounter_date=("START", "min"),
        latest_encounter_date=("START", "max"),
        total_claim_cost=("TOTAL_CLAIM_COST", "sum"),
        payer_coverage=("PAYER_COVERAGE", "sum"),
        patient_responsibility=("patient_responsibility", "sum"),
        emergency_visits=("is_emergency", "sum"),
        inpatient_visits=("is_inpatient", "sum"),
        wellness_visits=("is_wellness", "sum"),
    )
    result = result.rename(columns={"PATIENT": "patient_id"})
    result["coverage_ratio"] = np.where(
        result["total_claim_cost"] > 0,
        result["payer_coverage"] / result["total_claim_cost"],
        0.0,
    )
    return result


def build_claim_transaction_features(claim_transactions: pd.DataFrame) -> pd.DataFrame:
    """Aggregate financial claim transactions to patient level."""
    required = ["ID", "CLAIMID", "PATIENTID", "AMOUNT", "PAYMENTS", "ADJUSTMENTS", "OUTSTANDING"]
    require_columns(claim_transactions, required, "claims_transactions")
    frame = claim_transactions[required].copy()
    for column in ["AMOUNT", "PAYMENTS", "ADJUSTMENTS", "OUTSTANDING"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce").fillna(0)

    return (
        frame.groupby("PATIENTID", as_index=False)
        .agg(
            claim_transaction_count=("ID", "nunique"),
            claim_count=("CLAIMID", "nunique"),
            transaction_amount=("AMOUNT", "sum"),
            payments=("PAYMENTS", "sum"),
            adjustments=("ADJUSTMENTS", "sum"),
            outstanding_amount=("OUTSTANDING", "sum"),
        )
        .rename(columns={"PATIENTID": "patient_id"})
    )


def _description_flag(conditions: pd.DataFrame, pattern: str, output_name: str) -> pd.DataFrame:
    mask = conditions["DESCRIPTION"].fillna("").str.contains(pattern, case=False, regex=True)
    return (
        conditions.assign(_flag=mask)
        .groupby("PATIENT", as_index=False)["_flag"]
        .max()
        .rename(columns={"PATIENT": "patient_id", "_flag": output_name})
    )


def build_condition_features(conditions: pd.DataFrame) -> pd.DataFrame:
    """Create transparent condition flags from description text."""
    require_columns(conditions, ["PATIENT", "DESCRIPTION"], "conditions")
    patterns = {
        "diabetes_flag": r"diabet|prediabet",
        "hypertension_flag": r"hypertension|high blood pressure",
        "heart_disease_flag": r"coronary|heart disease|myocardial|cardiac",
        "kidney_disease_flag": r"kidney|renal",
        "obesity_condition_flag": r"obes",
        "cancer_flag": r"cancer|carcinoma|malignant|neoplasm",
        "chronic_pain_flag": r"chronic pain|fibromyalgia|osteoarthritis|arthritis",
    }

    patient_ids = conditions[["PATIENT"]].drop_duplicates().rename(columns={"PATIENT": "patient_id"})
    result = patient_ids
    for output_name, pattern in patterns.items():
        flag = _description_flag(conditions, pattern, output_name)
        result = result.merge(flag, on="patient_id", how="left", validate="one_to_one")
    flag_columns = list(patterns)
    result[flag_columns] = result[flag_columns].fillna(False).astype(bool)
    return result


def build_latest_observation_features(observations: pd.DataFrame) -> pd.DataFrame:
    """Extract the latest numeric BMI and blood-pressure readings per patient."""
    require_columns(observations, ["DATE", "PATIENT", "DESCRIPTION", "VALUE"], "observations")
    frame = observations[["DATE", "PATIENT", "DESCRIPTION", "VALUE"]].copy()
    frame["DATE"] = _to_naive_datetime(frame["DATE"])
    frame["numeric_value"] = pd.to_numeric(frame["VALUE"], errors="coerce")

    metric_patterns = {
        "latest_bmi": r"Body mass index \(BMI\) \[Ratio\]|^BMI$",
        "latest_systolic_bp": r"Systolic Blood Pressure",
        "latest_diastolic_bp": r"Diastolic Blood Pressure",
        "latest_gfr": r"Glomerular filtration rate|GFR",
    }

    frames: list[pd.DataFrame] = []
    for output_name, pattern in metric_patterns.items():
        metric = frame.loc[
            frame["DESCRIPTION"].fillna("").str.contains(pattern, case=False, regex=True)
            & frame["numeric_value"].notna()
        ].sort_values(["PATIENT", "DATE"])
        latest = (
            metric.drop_duplicates("PATIENT", keep="last")[["PATIENT", "numeric_value"]]
            .rename(columns={"PATIENT": "patient_id", "numeric_value": output_name})
        )
        frames.append(latest)

    patient_ids = frame[["PATIENT"]].drop_duplicates().rename(columns={"PATIENT": "patient_id"})
    result = patient_ids
    for metric in frames:
        result = result.merge(metric, on="patient_id", how="left", validate="one_to_one")
    return result


def build_treatment_features(medications: pd.DataFrame, careplans: pd.DataFrame, reference_date: pd.Timestamp) -> pd.DataFrame:
    """Count active medications and care plans at the reference date."""
    require_columns(medications, ["PATIENT", "START", "STOP", "DESCRIPTION"], "medications")
    require_columns(careplans, ["PATIENT", "START", "STOP", "DESCRIPTION"], "careplans")

    def active_counts(frame: pd.DataFrame, prefix: str) -> pd.DataFrame:
        temp = frame.copy()
        temp["START"] = _to_naive_datetime(temp["START"])
        temp["STOP"] = _to_naive_datetime(temp["STOP"])
        temp["is_active"] = (
            (temp["START"] <= reference_date)
            & (temp["STOP"].isna() | (temp["STOP"] >= reference_date))
        )
        return (
            temp.groupby("PATIENT", as_index=False)
            .agg(**{
                f"{prefix}_records": ("DESCRIPTION", "size"),
                f"active_{prefix}": ("is_active", "sum"),
            })
            .rename(columns={"PATIENT": "patient_id"})
        )

    medication_features = active_counts(medications, "medications")
    careplan_features = active_counts(careplans, "careplans")
    return medication_features.merge(careplan_features, on="patient_id", how="outer", validate="one_to_one")
