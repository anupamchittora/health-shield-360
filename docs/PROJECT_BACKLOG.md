# Project backlog

## Epic 1 — Data foundation

- [ ] Validate all 18 expected CSV files.
- [ ] Standardise identifiers as strings.
- [ ] Parse dates consistently.
- [ ] Quantify nulls and duplicates.
- [ ] Document meaningful versus problematic missing values.

## Epic 2 — Patient and payer protection features

- [ ] Calculate age and alive status.
- [ ] Identify the current payer at the reference date.
- [ ] Count payer transitions.
- [ ] Flag currently uninsured customers.
- [ ] Detect policy periods approaching expiry.

## Epic 3 — Claims and utilisation

- [ ] Aggregate encounter cost and payer coverage.
- [ ] Derive patient responsibility and coverage ratio.
- [ ] Count encounter classes.
- [ ] Reconcile claim transactions to claim headers.
- [ ] Detect high-cost utilisation.

## Epic 4 — Health support features

- [ ] Create condition flags.
- [ ] Extract latest BMI and blood-pressure observations.
- [ ] Count active medications and care plans.
- [ ] Add preventive-care indicators.

## Epic 5 — Explainable benefit recommendation

- [ ] Finalise score thresholds with documented assumptions.
- [ ] Generate recommendation and reason.
- [ ] Test score boundaries.
- [ ] Review for unfair proxy use and inappropriate health/credit linkage.

## Epic 6 — Power BI and storytelling

- [ ] Export star-schema tables.
- [ ] Build executive overview.
- [ ] Build protection-gap and claims pages.
- [ ] Build customer drill-through.
- [ ] Add methodology, caveats and responsible-use page.
