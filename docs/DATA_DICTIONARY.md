# Analytical data dictionary

## Dataset version

This project uses the November 2021 Synthea CSV archive with 1,163 total patient records and 1,000 living synthetic patients at the inferred reference date.

## Primary keys and relationships

| Table | Key | Important foreign keys |
|---|---|---|
| patients | `Id` | — |
| payer_transitions | composite membership period | `PATIENT`, `PAYER`, `SECONDARY_PAYER` |
| payers | `Id` | — |
| encounters | `Id` | `PATIENT`, `ORGANIZATION`, `PROVIDER`, `PAYER` |
| claims | `Id` | `PATIENTID`, `PROVIDERID`, `PRIMARYPATIENTINSURANCEID`, `APPOINTMENTID` |
| claims_transactions | `ID` | `CLAIMID`, `PATIENTID`, `APPOINTMENTID`, `PATIENTINSURANCEID` |
| conditions | natural event key | `PATIENT`, `ENCOUNTER` |
| observations | natural event key | `PATIENT`, `ENCOUNTER` |
| medications | natural event key | `PATIENT`, `PAYER`, `ENCOUNTER` |
| procedures | natural event key | `PATIENT`, `ENCOUNTER` |
| organizations | `Id` | — |
| providers | `Id` | `ORGANIZATION` |

## Source schema adaptations

| Business field | November 2021 source | Project handling |
|---|---|---|
| Policy start | `payer_transitions.START_YEAR` | Normalised internally to `policy_start_date` |
| Policy end | `payer_transitions.END_YEAR` | Normalised internally to `policy_end_date` |
| Plan ownership | `payer_transitions.OWNERSHIP` | Normalised internally to `plan_ownership` |
| Income | Social-needs row in `observations` | Latest numeric household-income response per patient |
| Reference date | Latest clinical/observation activity | Policy end dates are excluded because they may extend into the future |

## Final customer table

| Column | Type | Definition |
|---|---|---|
| `patient_id` | string | Synthetic patient identifier |
| `age` | integer | Age at the dataset reference date or death date |
| `is_alive` | boolean | `DEATHDATE` is missing |
| `income` | numeric | Latest observed annual household income where available |
| `income_available` | boolean | A valid income value is available |
| `income_source` | string | Source used for income derivation |
| `current_payer_id` | string | Payer selected for the reference-date policy state |
| `current_payer_name` | string | Human-readable payer name |
| `policy_active` | boolean | Selected policy period covers the reference date |
| `currently_uninsured` | boolean | No active policy or payer is `NO_INSURANCE` |
| `payer_change_count` | integer | Number of distinct historical payers |
| `total_encounters` | integer | Distinct encounter count |
| `emergency_visits` | integer | Emergency encounter count |
| `inpatient_visits` | integer | Inpatient encounter count |
| `wellness_visits` | integer | Wellness encounter count |
| `total_claim_cost` | numeric | Sum of encounter total claim cost |
| `payer_coverage` | numeric | Sum covered by payer at encounter level |
| `patient_responsibility` | numeric | `total_claim_cost - payer_coverage`, floored at zero |
| `coverage_ratio` | numeric | Payer coverage divided by total claim cost; null when no cost exists |
| `responsibility_income_ratio` | numeric | Patient responsibility divided by observed income; null when income is unavailable |
| `diabetes_flag` | boolean | Diabetes or prediabetes description match |
| `hypertension_flag` | boolean | Hypertension description match |
| `heart_disease_flag` | boolean | Heart/coronary condition description match |
| `kidney_disease_flag` | boolean | Kidney/renal condition description match |
| `obesity_flag` | boolean | Obesity condition match or latest adult BMI >= 30 |
| `latest_bmi` | numeric | Latest adult BMI observation, excluding BMI percentile rows |
| `latest_systolic_bp` | numeric | Latest systolic blood pressure observation |
| `latest_diastolic_bp` | numeric | Latest diastolic blood pressure observation |
| `latest_gfr` | numeric | Latest matching kidney-function observation |
| `protection_gap_score` | integer | Explainable financial-protection score, 0–100 |
| `health_support_score` | integer | Explainable health-support score, 0–100 |
| `recommended_benefit` | category | Rule-based next-best-benefit segment |
| `recommendation_reason` | string | Human-readable explanation of the recommendation |

The rules are analytical hypotheses for an educational prototype, not medical or actuarial advice.
