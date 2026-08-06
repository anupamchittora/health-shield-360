# November 2021 dataset update

The project was migrated from the earlier 108-patient sample to the supplied November 2021 Synthea archive.

## Actual scale

- 1,163 total patient rows
- 1,000 living synthetic patients
- 163 deceased historical records
- 18 CSV files
- 1,835,567 source rows

## Code changes

1. Added support for `payer_transitions.START_YEAR`, `END_YEAR` and `OWNERSHIP` while retaining compatibility with the older column names.
2. Derived latest household income from the social-needs observation because `patients.csv` has no `INCOME` column.
3. Excluded policy end dates when inferring the analytical reference date.
4. Selected policy status active on the reference date rather than simply choosing the latest future transition.
5. Updated BMI matching for the exact `Body Mass Index` description and excluded BMI percentile rows.
6. Removed 249 exact duplicate observation rows before feature engineering.
7. Preserved missing income as unknown instead of converting it to zero.
8. Separated Member 3 health-only scoring from full integrated protection scoring.
9. Hardened Boolean and missing-value handling in `scoring.py`.
10. Regenerated all interim, processed, Power BI and validation outputs.

## Validation result

- Pipeline output: 1,163 unique customer rows
- Automated tests: 12 passed
- All five notebooks executed without errors
- Dataset reference date: 19 November 2021
