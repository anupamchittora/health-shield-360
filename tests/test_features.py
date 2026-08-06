import pandas as pd

from src.features import build_current_payer_features, build_patient_features


def test_patient_income_can_be_derived_from_observations() -> None:
    patients = pd.DataFrame(
        {
            "Id": ["p1"],
            "BIRTHDATE": ["1990-01-01"],
            "DEATHDATE": [None],
            "GENDER": ["F"],
            "CITY": ["Boston"],
            "STATE": ["Massachusetts"],
        }
    )
    observations = pd.DataFrame(
        {
            "DATE": ["2020-01-01", "2021-01-01"],
            "PATIENT": ["p1", "p1"],
            "DESCRIPTION": [
                "During the past year what was the total combined income for you and the family members you live with?",
                "During the past year what was the total combined income for you and the family members you live with?",
            ],
            "VALUE": ["50000", "60000"],
        }
    )
    result = build_patient_features(patients, pd.Timestamp("2021-11-19"), observations)
    assert result.loc[0, "income"] == 60000
    assert bool(result.loc[0, "income_available"])


def test_nov2021_payer_transition_schema_is_supported() -> None:
    transitions = pd.DataFrame(
        {
            "PATIENT": ["p1"],
            "START_YEAR": ["2021-01-01T00:00:00Z"],
            "END_YEAR": ["2022-01-01T00:00:00Z"],
            "PAYER": ["payer1"],
            "OWNERSHIP": ["Self"],
        }
    )
    payers = pd.DataFrame({"Id": ["payer1"], "NAME": ["Example Payer"]})
    result = build_current_payer_features(
        transitions,
        payers,
        pd.Timestamp("2021-11-19"),
    )
    assert bool(result.loc[0, "policy_active"])
    assert not bool(result.loc[0, "currently_uninsured"])
