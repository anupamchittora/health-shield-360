# Pipeline validation summary

- Dataset reference date: **2021-11-19**
- Source patient rows: **1,163**
- Source rows across 18 CSVs: **1,835,567**
- Customer-level output rows: **1,163**
- Unique customer identifiers: **1,163**
- Living synthetic patients: **1,000**
- Customers with income available: **911**
- Currently uninsured living customers: **126**
- Total claim cost for living customers: **205,901,820.63**
- Payer coverage for living customers: **48,784,528.28**
- Patient responsibility for living customers: **157,117,292.35**

## Recommendation distribution

- Super top-up or hospital protection: **680**
- Not eligible - deceased record: **163**
- Comprehensive cover plus chronic-care support: **160**
- Essential health protection: **126**
- Maintain cover and loyalty benefits: **29**
- Preventive wellness benefits: **5**

## Validation notes

- The November 2021 Synthea export contains 1,163 patients, despite often being described as a 1,000-patient sample.
- Income is derived from the latest social-needs observation when available because this patients.csv has no INCOME column.
- Recommendations are educational, rule-based segments—not medical diagnoses, actuarial premiums, or underwriting decisions.
