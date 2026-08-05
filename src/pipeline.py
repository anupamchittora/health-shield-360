from __future__ import annotations

import pandas as pd

from src.config import INTERIM_DATA_DIR, POWERBI_DATA_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR
from src.features import (
    build_claim_transaction_features,
    build_condition_features,
    build_current_payer_features,
    build_encounter_features,
    build_latest_observation_features,
    build_patient_features,
    build_treatment_features,
)
from src.io_utils import read_csv_table, write_csv
from src.scoring import add_recommendations, calculate_scores


def infer_reference_date(*frames: pd.DataFrame) -> pd.Timestamp:
    """Use the latest valid date across supplied Series/DataFrames as the analysis reference date."""
    candidates: list[pd.Timestamp] = []
    date_columns = ["START", "STOP", "DATE", "START_DATE", "END_DATE", "SERVICEDATE"]
    for frame in frames:
        for column in date_columns:
            if column in frame:
                maximum = pd.to_datetime(frame[column], errors="coerce", utc=True).max()
                if pd.notna(maximum):
                    # Convert timezone-aware clinical timestamps to a timezone-naive calendar date
                    # so they can be compared safely with date-only patient and policy fields.
                    candidates.append(pd.Timestamp(maximum).tz_convert(None).normalize())
    if not candidates:
        raise ValueError("No valid date was found to infer the dataset reference date")
    return max(candidates)


def run_pipeline() -> pd.DataFrame:
    """Build and export the complete patient-level analytical dataset."""
    patients = read_csv_table(RAW_DATA_DIR, "patients.csv")
    payers = read_csv_table(RAW_DATA_DIR, "payers.csv")
    payer_transitions = read_csv_table(RAW_DATA_DIR, "payer_transitions.csv")
    encounters = read_csv_table(RAW_DATA_DIR, "encounters.csv")
    claims_transactions = read_csv_table(RAW_DATA_DIR, "claims_transactions.csv")
    conditions = read_csv_table(RAW_DATA_DIR, "conditions.csv")
    observations = read_csv_table(RAW_DATA_DIR, "observations.csv")
    medications = read_csv_table(RAW_DATA_DIR, "medications.csv")
    careplans = read_csv_table(RAW_DATA_DIR, "careplans.csv")

    reference_date = infer_reference_date(encounters, observations, payer_transitions)

    patient_features = build_patient_features(patients, reference_date)
    payer_features = build_current_payer_features(payer_transitions, payers, reference_date)
    encounter_features = build_encounter_features(encounters)
    transaction_features = build_claim_transaction_features(claims_transactions)
    condition_features = build_condition_features(conditions)
    observation_features = build_latest_observation_features(observations)
    treatment_features = build_treatment_features(medications, careplans, reference_date)

    write_csv(patient_features.merge(payer_features, on="patient_id", how="left", validate="one_to_one"),
              INTERIM_DATA_DIR / "patient_payer_features.csv")
    write_csv(encounter_features.merge(transaction_features, on="patient_id", how="outer", validate="one_to_one"),
              INTERIM_DATA_DIR / "claims_utilisation_features.csv")
    write_csv(condition_features.merge(observation_features, on="patient_id", how="outer", validate="one_to_one")
              .merge(treatment_features, on="patient_id", how="outer", validate="one_to_one"),
              INTERIM_DATA_DIR / "risk_benefit_features.csv")

    customer = patient_features
    for frame in [payer_features, encounter_features, transaction_features, condition_features, observation_features, treatment_features]:
        customer = customer.merge(frame, on="patient_id", how="left", validate="one_to_one")

    numeric_fill_zero = [
        "total_encounters", "total_claim_cost", "payer_coverage", "patient_responsibility",
        "emergency_visits", "inpatient_visits", "wellness_visits", "claim_transaction_count",
        "claim_count", "transaction_amount", "payments", "adjustments", "outstanding_amount",
        "medications_records", "active_medications", "careplans_records", "active_careplans",
    ]
    for column in numeric_fill_zero:
        if column in customer:
            customer[column] = pd.to_numeric(customer[column], errors="coerce").fillna(0)

    customer["responsibility_income_ratio"] = (
        customer["patient_responsibility"] / customer["income"].replace(0, pd.NA)
    ).fillna(0)
    customer["obesity_flag"] = (
        customer.get("obesity_condition_flag", False).fillna(False).astype(bool)
        | (pd.to_numeric(customer.get("latest_bmi"), errors="coerce") >= 30).fillna(False)
    )

    customer = calculate_scores(customer)
    customer = add_recommendations(customer)
    write_csv(customer, PROCESSED_DATA_DIR / "customer_health_360.csv")

    # Power BI star-schema exports. Keep raw fact grain where useful and a compact recommendation table.
    dim_patient_cols = ["patient_id", "age", "is_alive", "gender", "income", "city", "state"]
    write_csv(customer[dim_patient_cols], POWERBI_DATA_DIR / "dim_patient.csv")
    write_csv(
        payers.rename(columns={"Id": "payer_id", "NAME": "payer_name"}),
        POWERBI_DATA_DIR / "dim_payer.csv",
    )
    organizations = read_csv_table(RAW_DATA_DIR, "organizations.csv")
    write_csv(
        organizations.rename(columns={"Id": "organization_id", "NAME": "organization_name"}),
        POWERBI_DATA_DIR / "dim_organization.csv",
    )
    write_csv(encounters, POWERBI_DATA_DIR / "fact_encounter.csv")
    write_csv(claims_transactions, POWERBI_DATA_DIR / "fact_claim_transaction.csv")
    recommendation_cols = [
        "patient_id", "current_payer_name", "currently_uninsured", "coverage_ratio",
        "responsibility_income_ratio", "protection_gap_score", "health_support_score",
        "recommended_benefit", "recommendation_reason",
    ]
    write_csv(customer[recommendation_cols], POWERBI_DATA_DIR / "customer_recommendation.csv")

    return customer
