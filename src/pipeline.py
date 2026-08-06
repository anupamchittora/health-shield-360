from __future__ import annotations

import pandas as pd

<<<<<<< HEAD
from src.config import (
    INTERIM_DATA_DIR,
    POWERBI_DATA_DIR,
    PROCESSED_DATA_DIR,
    RAW_DATA_DIR,
    REPORTS_DIR,
)
=======
from src.config import INTERIM_DATA_DIR, POWERBI_DATA_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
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
<<<<<<< HEAD
from src.scoring import add_recommendations, calculate_health_support_score, calculate_scores


def infer_reference_date(*frames: pd.DataFrame) -> pd.Timestamp:
    """Infer the latest observed service/start date across supplied tables.

    Policy end dates are intentionally excluded because Synthea often generates
    an end date one year beyond the last clinical event. Including those dates
    would incorrectly age patients and mark active treatments as inactive.
    """
    candidates: list[pd.Timestamp] = []
    date_columns = ["START", "STOP", "DATE", "SERVICEDATE", "START_DATE", "START_YEAR"]
    for frame in frames:
        for column in date_columns:
            if column in frame.columns:
                maximum = pd.to_datetime(frame[column], errors="coerce", utc=True).max()
                if pd.notna(maximum):
                    candidates.append(pd.Timestamp(maximum).tz_convert(None).normalize())
    if not candidates:
        raise ValueError("No valid observed date was found to infer the dataset reference date")
    return max(candidates)


def _write_validation_reports(
    customer: pd.DataFrame,
    reference_date: pd.Timestamp,
    source_row_counts: dict[str, int],
) -> None:
    """Write compact reproducibility and portfolio summary reports."""
    distribution = (
        customer["recommended_benefit"]
        .value_counts(dropna=False)
        .rename_axis("recommended_benefit")
        .reset_index(name="customer_count")
    )
    write_csv(distribution, REPORTS_DIR / "recommendation_distribution.csv")

    living = customer.loc[customer["is_alive"].fillna(False)].copy()
    summary_lines = [
        "# Pipeline validation summary",
        "",
        f"- Dataset reference date: **{reference_date.date()}**",
        f"- Source patient rows: **{source_row_counts.get('patients.csv', 0):,}**",
        f"- Source rows across 18 CSVs: **{sum(source_row_counts.values()):,}**",
        f"- Customer-level output rows: **{len(customer):,}**",
        f"- Unique customer identifiers: **{customer['patient_id'].nunique():,}**",
        f"- Living synthetic patients: **{len(living):,}**",
        f"- Customers with income available: **{int(customer['income_available'].sum()):,}**",
        f"- Currently uninsured living customers: **{int(living['currently_uninsured'].sum()):,}**",
        f"- Total claim cost for living customers: **{living['total_claim_cost'].sum():,.2f}**",
        f"- Payer coverage for living customers: **{living['payer_coverage'].sum():,.2f}**",
        f"- Patient responsibility for living customers: **{living['patient_responsibility'].sum():,.2f}**",
        "",
        "## Recommendation distribution",
        "",
    ]
    for row in distribution.itertuples(index=False):
        summary_lines.append(f"- {row.recommended_benefit}: **{row.customer_count:,}**")
    summary_lines.extend(
        [
            "",
            "## Validation notes",
            "",
            "- The November 2021 Synthea export contains 1,163 patients, despite often being described as a 1,000-patient sample.",
            "- Income is derived from the latest social-needs observation when available because this patients.csv has no INCOME column.",
            "- Recommendations are educational, rule-based segments—not medical diagnoses, actuarial premiums, or underwriting decisions.",
        ]
    )
    (REPORTS_DIR / "pipeline_validation_summary.md").write_text(
        "\n".join(summary_lines) + "\n",
        encoding="utf-8",
    )


=======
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


>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
def run_pipeline() -> pd.DataFrame:
    """Build and export the complete patient-level analytical dataset."""
    patients = read_csv_table(RAW_DATA_DIR, "patients.csv")
    payers = read_csv_table(RAW_DATA_DIR, "payers.csv")
    payer_transitions = read_csv_table(RAW_DATA_DIR, "payer_transitions.csv")
    encounters = read_csv_table(RAW_DATA_DIR, "encounters.csv")
    claims_transactions = read_csv_table(RAW_DATA_DIR, "claims_transactions.csv")
    conditions = read_csv_table(RAW_DATA_DIR, "conditions.csv")
    observations = read_csv_table(RAW_DATA_DIR, "observations.csv")
<<<<<<< HEAD
    # Remove exact duplicate observations (249 rows in this source archive).
    observations = observations.drop_duplicates().reset_index(drop=True)
    medications = read_csv_table(RAW_DATA_DIR, "medications.csv")
    careplans = read_csv_table(RAW_DATA_DIR, "careplans.csv")

    # Latest clinical/observation activity is the analytical reference date.
    reference_date = infer_reference_date(encounters, observations)

    patient_features = build_patient_features(patients, reference_date, observations)
=======
    medications = read_csv_table(RAW_DATA_DIR, "medications.csv")
    careplans = read_csv_table(RAW_DATA_DIR, "careplans.csv")

    reference_date = infer_reference_date(encounters, observations, payer_transitions)

    patient_features = build_patient_features(patients, reference_date)
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
    payer_features = build_current_payer_features(payer_transitions, payers, reference_date)
    encounter_features = build_encounter_features(encounters)
    transaction_features = build_claim_transaction_features(claims_transactions)
    condition_features = build_condition_features(conditions)
    observation_features = build_latest_observation_features(observations)
    treatment_features = build_treatment_features(medications, careplans, reference_date)

<<<<<<< HEAD
    patient_payer = patient_features.merge(
        payer_features,
        on="patient_id",
        how="left",
        validate="one_to_one",
    )
    claims_utilisation = encounter_features.merge(
        transaction_features,
        on="patient_id",
        how="outer",
        validate="one_to_one",
    )
    risk_benefit = (
        condition_features
        .merge(observation_features, on="patient_id", how="outer", validate="one_to_one")
        .merge(treatment_features, on="patient_id", how="outer", validate="one_to_one")
    )
    risk_benefit["obesity_flag"] = (
        risk_benefit.get("obesity_condition_flag", pd.Series(False, index=risk_benefit.index))
        .astype("boolean")
        .fillna(False)
        .astype(bool)
        | (pd.to_numeric(risk_benefit.get("latest_bmi"), errors="coerce") >= 30).fillna(False)
    )
    risk_benefit = calculate_health_support_score(risk_benefit)

    write_csv(patient_payer, INTERIM_DATA_DIR / "patient_payer_features.csv")
    write_csv(claims_utilisation, INTERIM_DATA_DIR / "claims_utilisation_features.csv")
    write_csv(risk_benefit, INTERIM_DATA_DIR / "risk_benefit_features.csv")

    customer = patient_features
    for frame in [
        payer_features,
        encounter_features,
        transaction_features,
        condition_features,
        observation_features,
        treatment_features,
    ]:
        customer = customer.merge(frame, on="patient_id", how="left", validate="one_to_one")

    numeric_fill_zero = [
        "total_encounters",
        "total_claim_cost",
        "payer_coverage",
        "patient_responsibility",
        "emergency_visits",
        "inpatient_visits",
        "wellness_visits",
        "claim_transaction_count",
        "claim_count",
        "transaction_amount",
        "payments",
        "adjustments",
        "outstanding_amount",
        "medications_records",
        "active_medications",
        "careplans_records",
        "active_careplans",
    ]
    for column in numeric_fill_zero:
        if column in customer.columns:
            customer[column] = pd.to_numeric(customer[column], errors="coerce").fillna(0)

    customer["responsibility_income_ratio"] = (
        customer["patient_responsibility"]
        / customer["income"].where(pd.to_numeric(customer["income"], errors="coerce") > 0)
    )
    customer["obesity_flag"] = (
        customer.get("obesity_condition_flag", pd.Series(False, index=customer.index))
        .astype("boolean")
        .fillna(False)
        .astype(bool)
=======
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
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
        | (pd.to_numeric(customer.get("latest_bmi"), errors="coerce") >= 30).fillna(False)
    )

    customer = calculate_scores(customer)
    customer = add_recommendations(customer)
    write_csv(customer, PROCESSED_DATA_DIR / "customer_health_360.csv")

<<<<<<< HEAD
    # Power BI star-schema exports. Raw facts remain at their original grain.
    dim_patient_cols = [
        "patient_id",
        "age",
        "is_alive",
        "gender",
        "income",
        "income_available",
        "income_source",
        "city",
        "state",
    ]
=======
    # Power BI star-schema exports. Keep raw fact grain where useful and a compact recommendation table.
    dim_patient_cols = ["patient_id", "age", "is_alive", "gender", "income", "city", "state"]
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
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
<<<<<<< HEAD
        "patient_id",
        "current_payer_name",
        "policy_active",
        "currently_uninsured",
        "coverage_ratio",
        "responsibility_income_ratio",
        "income_available",
        "protection_gap_score",
        "health_support_score",
        "recommended_benefit",
        "recommendation_reason",
    ]
    write_csv(customer[recommendation_cols], POWERBI_DATA_DIR / "customer_recommendation.csv")

    source_row_counts = {}
    for path in sorted(RAW_DATA_DIR.glob("*.csv")):
        with path.open("r", encoding="utf-8", errors="ignore") as handle:
            source_row_counts[path.name] = max(sum(1 for _ in handle) - 1, 0)
    _write_validation_reports(customer, reference_date, source_row_counts)

=======
        "patient_id", "current_payer_name", "currently_uninsured", "coverage_ratio",
        "responsibility_income_ratio", "protection_gap_score", "health_support_score",
        "recommended_benefit", "recommendation_reason",
    ]
    write_csv(customer[recommendation_cols], POWERBI_DATA_DIR / "customer_recommendation.csv")

>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
    return customer
