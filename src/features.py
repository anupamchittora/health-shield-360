from __future__ import annotations

import numpy as np
import pandas as pd

from src.io_utils import require_columns


<<<<<<< HEAD
INCOME_DESCRIPTION_PATTERN = r"total combined income"


=======
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
def _to_naive_datetime(series: pd.Series) -> pd.Series:
    """Parse mixed date/time text as UTC and return timezone-naive timestamps."""
    return pd.to_datetime(series, errors="coerce", utc=True).dt.tz_convert(None)


<<<<<<< HEAD
def _first_existing_column(frame: pd.DataFrame, candidates: list[str], table_name: str) -> str:
    """Return the first available schema alias or raise a readable error."""
    for column in candidates:
        if column in frame.columns:
            return column
    raise ValueError(
        f"{table_name} must contain one of these columns: {candidates}. "
        f"Available columns: {list(frame.columns)}"
    )


def _latest_income_from_observations(observations: pd.DataFrame) -> pd.DataFrame:
    """Extract the latest self-reported annual household income for each patient."""
    require_columns(observations, ["DATE", "PATIENT", "DESCRIPTION", "VALUE"], "observations")
    frame = observations[["DATE", "PATIENT", "DESCRIPTION", "VALUE"]].copy()
    income_rows = frame.loc[
        frame["DESCRIPTION"].fillna("").str.contains(
            INCOME_DESCRIPTION_PATTERN,
            case=False,
            regex=True,
        )
    ].copy()
    income_rows["DATE"] = _to_naive_datetime(income_rows["DATE"])
    income_rows["observed_income"] = pd.to_numeric(income_rows["VALUE"], errors="coerce")
    income_rows = income_rows.loc[income_rows["observed_income"].notna()]

    if income_rows.empty:
        return pd.DataFrame(
            columns=["patient_id", "observed_income", "income_observation_date"]
        )

    return (
        income_rows.sort_values(["PATIENT", "DATE"])
        .drop_duplicates("PATIENT", keep="last")
        .rename(
            columns={
                "PATIENT": "patient_id",
                "DATE": "income_observation_date",
            }
        )[["patient_id", "observed_income", "income_observation_date"]]
    )


def build_patient_features(
    patients: pd.DataFrame,
    reference_date: pd.Timestamp,
    observations: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Create one row per patient and derive income from the best available source.

    The November 2021 Synthea export does not include ``patients.INCOME``. When
    observations are supplied, the latest social-needs income response is used.
    Older Synthea exports that contain ``patients.INCOME`` remain supported.
    """
    required = ["Id", "BIRTHDATE", "DEATHDATE", "GENDER", "CITY", "STATE"]
    require_columns(patients, required, "patients")

    selected = required + (["INCOME"] if "INCOME" in patients.columns else [])
    result = patients[selected].copy()
=======
def build_patient_features(patients: pd.DataFrame, reference_date: pd.Timestamp) -> pd.DataFrame:
    """Create the one-row-per-patient demographic base."""
    required = ["Id", "BIRTHDATE", "DEATHDATE", "GENDER", "INCOME", "CITY", "STATE"]
    require_columns(patients, required, "patients")

    result = patients[required].copy()
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
    result["BIRTHDATE"] = _to_naive_datetime(result["BIRTHDATE"])
    result["DEATHDATE"] = _to_naive_datetime(result["DEATHDATE"])

    # [GENAI-SUGGESTED] Initial age calculation was drafted with AI assistance.
<<<<<<< HEAD
    # [HUMAN-REVIEWED] It uses completed years, handles birthdays and preserves deceased records.
=======
    # [HUMAN-REVIEWED] It uses completed years, handles future birthdays and preserves deceased records.
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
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
<<<<<<< HEAD
=======
            "INCOME": "income",
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
            "CITY": "city",
            "STATE": "state",
        }
    )
<<<<<<< HEAD

    if "INCOME" in result.columns:
        result["income"] = pd.to_numeric(result.pop("INCOME"), errors="coerce")
        result["income_source"] = np.where(
            result["income"].notna(),
            "patients.csv INCOME",
            "Unavailable",
        )
    else:
        result["income"] = np.nan
        result["income_source"] = "Unavailable"
    result["income_observation_date"] = pd.NaT

    if observations is not None:
        observed_income = _latest_income_from_observations(observations)
        result = result.merge(observed_income, on="patient_id", how="left", validate="one_to_one")
        has_observed_income = result["observed_income"].notna()
        result.loc[has_observed_income, "income"] = result.loc[has_observed_income, "observed_income"]
        result.loc[has_observed_income, "income_source"] = (
            "Latest Synthea social-needs household-income observation"
        )
        result["income_observation_date"] = result["income_observation_date_y"].combine_first(
            result["income_observation_date_x"]
        )
        result = result.drop(
            columns=[
                "observed_income",
                "income_observation_date_x",
                "income_observation_date_y",
            ]
        )

    result["income"] = pd.to_numeric(result["income"], errors="coerce")
    result["income_available"] = result["income"].notna()
    return result[
        [
            "patient_id",
            "age",
            "is_alive",
            "gender",
            "income",
            "income_available",
            "income_source",
            "income_observation_date",
            "city",
            "state",
        ]
    ]
=======
    return result[["patient_id", "age", "is_alive", "gender", "income", "city", "state"]]
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0


def build_current_payer_features(
    payer_transitions: pd.DataFrame,
    payers: pd.DataFrame,
    reference_date: pd.Timestamp,
) -> pd.DataFrame:
<<<<<<< HEAD
    """Select each patient's policy state at the reference date and summarise history.

    Supports both Synthea schemas:
    - ``START_DATE`` / ``END_DATE`` / ``PLAN_OWNERSHIP``
    - ``START_YEAR`` / ``END_YEAR`` / ``OWNERSHIP``
    """
    require_columns(payer_transitions, ["PATIENT", "PAYER"], "payer_transitions")
    require_columns(payers, ["Id", "NAME"], "payers")

    start_col = _first_existing_column(
        payer_transitions, ["START_DATE", "START_YEAR"], "payer_transitions"
    )
    end_col = _first_existing_column(
        payer_transitions, ["END_DATE", "END_YEAR"], "payer_transitions"
    )
    ownership_col = _first_existing_column(
        payer_transitions, ["PLAN_OWNERSHIP", "OWNERSHIP"], "payer_transitions"
    )

    transitions = payer_transitions.rename(
        columns={
            start_col: "START_DATE",
            end_col: "END_DATE",
            ownership_col: "PLAN_OWNERSHIP",
        }
    ).copy()
    transitions["START_DATE"] = _to_naive_datetime(transitions["START_DATE"])
    transitions["END_DATE"] = _to_naive_datetime(transitions["END_DATE"])

    active_mask = (
        (transitions["START_DATE"] <= reference_date)
        & (transitions["END_DATE"].isna() | (transitions["END_DATE"] > reference_date))
    )
    active = (
        transitions.loc[active_mask]
        .sort_values(["PATIENT", "START_DATE", "END_DATE"])
        .drop_duplicates("PATIENT", keep="last")
        .copy()
    )

    # Keep a historical row for patients with no active policy so that policy history
    # remains visible, while ``policy_active`` and ``currently_uninsured`` remain accurate.
    latest_historical = (
        transitions.loc[transitions["START_DATE"] <= reference_date]
        .sort_values(["PATIENT", "START_DATE", "END_DATE"])
        .drop_duplicates("PATIENT", keep="last")
        .copy()
    )
    selected = latest_historical.set_index("PATIENT")
    if not active.empty:
        selected.update(active.set_index("PATIENT"))
    selected = selected.reset_index()
    active_patient_ids = set(active["PATIENT"].astype(str))

    payer_lookup = payers[["Id", "NAME"]].rename(
        columns={"Id": "current_payer_id", "NAME": "current_payer_name"}
    )
    selected = selected.rename(
=======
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
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
        columns={
            "PATIENT": "patient_id",
            "PAYER": "current_payer_id",
            "PLAN_OWNERSHIP": "plan_ownership",
            "START_DATE": "policy_start_date",
            "END_DATE": "policy_end_date",
        }
    )
<<<<<<< HEAD
    selected = selected.merge(payer_lookup, on="current_payer_id", how="left", validate="many_to_one")
    selected["policy_active"] = selected["patient_id"].astype(str).isin(active_patient_ids)
=======
    latest = latest.merge(payer_lookup, on="current_payer_id", how="left", validate="many_to_one")
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0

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

<<<<<<< HEAD
    result = selected[
=======
    result = latest[
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
        [
            "patient_id",
            "current_payer_id",
            "current_payer_name",
            "plan_ownership",
            "policy_start_date",
            "policy_end_date",
<<<<<<< HEAD
            "policy_active",
=======
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
        ]
    ].merge(history, on="patient_id", how="outer", validate="one_to_one")

    payer_text = result["current_payer_name"].fillna("").str.upper()
<<<<<<< HEAD
    result["currently_uninsured"] = (
        ~result["policy_active"].fillna(False)
        | result["current_payer_id"].isna()
        | payer_text.eq("NO_INSURANCE")
    )
    result["days_to_policy_end"] = (
        _to_naive_datetime(result["policy_end_date"]) - reference_date
    ).dt.days
    result["renewal_due_90_days"] = (
        result["policy_active"].fillna(False)
        & result["days_to_policy_end"].between(0, 90, inclusive="both")
    )
=======
    result["currently_uninsured"] = result["current_payer_id"].isna() | payer_text.eq("NO_INSURANCE")
    result["days_to_policy_end"] = (
        _to_naive_datetime(result["policy_end_date"]) - reference_date
    ).dt.days
    result["renewal_due_90_days"] = result["days_to_policy_end"].between(0, 90, inclusive="both")
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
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
<<<<<<< HEAD
    # [HUMAN-VALIDATED] Confirmed output is one row per patient and reconciles source totals.
=======
    # [HUMAN-VALIDATED] Confirmed output is exactly one row per patient and reconciles source totals.
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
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
<<<<<<< HEAD
        np.nan,
=======
        0.0,
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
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
<<<<<<< HEAD
    """Create transparent condition flags from condition-description text."""
=======
    """Create transparent condition flags from description text."""
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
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
<<<<<<< HEAD
    """Extract latest numeric BMI, blood-pressure and kidney-function readings."""
=======
    """Extract the latest numeric BMI and blood-pressure readings per patient."""
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
    require_columns(observations, ["DATE", "PATIENT", "DESCRIPTION", "VALUE"], "observations")
    frame = observations[["DATE", "PATIENT", "DESCRIPTION", "VALUE"]].copy()
    frame["DATE"] = _to_naive_datetime(frame["DATE"])
    frame["numeric_value"] = pd.to_numeric(frame["VALUE"], errors="coerce")

<<<<<<< HEAD
    # Exact/targeted patterns avoid selecting BMI percentile observations as adult BMI values.
    metric_patterns = {
        "latest_bmi": r"^Body Mass Index$|Body mass index \(BMI\) \[Ratio\]",
        "latest_systolic_bp": r"^Systolic Blood Pressure$",
        "latest_diastolic_bp": r"^Diastolic Blood Pressure$",
        "latest_gfr": r"Glomerular filtration rate|Estimated Glomerular Filtration Rate",
=======
    metric_patterns = {
        "latest_bmi": r"Body mass index \(BMI\) \[Ratio\]|^BMI$",
        "latest_systolic_bp": r"Systolic Blood Pressure",
        "latest_diastolic_bp": r"Diastolic Blood Pressure",
        "latest_gfr": r"Glomerular filtration rate|GFR",
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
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


<<<<<<< HEAD
def build_treatment_features(
    medications: pd.DataFrame,
    careplans: pd.DataFrame,
    reference_date: pd.Timestamp,
) -> pd.DataFrame:
    """Count total and active medications/care plans at the reference date."""
=======
def build_treatment_features(medications: pd.DataFrame, careplans: pd.DataFrame, reference_date: pd.Timestamp) -> pd.DataFrame:
    """Count active medications and care plans at the reference date."""
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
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
<<<<<<< HEAD
            .agg(
                **{
                    f"{prefix}_records": ("DESCRIPTION", "size"),
                    f"active_{prefix}": ("is_active", "sum"),
                }
            )
=======
            .agg(**{
                f"{prefix}_records": ("DESCRIPTION", "size"),
                f"active_{prefix}": ("is_active", "sum"),
            })
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
            .rename(columns={"PATIENT": "patient_id"})
        )

    medication_features = active_counts(medications, "medications")
    careplan_features = active_counts(careplans, "careplans")
<<<<<<< HEAD
    return medication_features.merge(
        careplan_features,
        on="patient_id",
        how="outer",
        validate="one_to_one",
    )
=======
    return medication_features.merge(careplan_features, on="patient_id", how="outer", validate="one_to_one")
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
