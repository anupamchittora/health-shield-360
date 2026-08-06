# Responsible GenAI and GitHub Copilot usage

## Required comment convention

Use comments only when AI materially influenced the code. Do not label ordinary autocomplete for brackets or variable names.

```python
# [GENAI-SUGGESTED] Copilot proposed a groupby/aggregation pattern for one row per patient.
# [HUMAN-REVIEWED] Checked aggregation grain, null handling, totals and duplicate behaviour.
```

Other accepted labels:

```python
# [GENAI-REFACTORED] AI suggested extracting repeated logic into a reusable function.
# [HUMAN-MODIFIED] Changed the proposal to avoid a many-to-many merge.
# [HUMAN-VALIDATED] Reconciled the result with source totals and unit tests.
```

## What must be recorded

For material AI assistance, add one row to `docs/GENAI_USAGE_LOG.md`:

- Date and team member.
- Tool used, such as GitHub Copilot or ChatGPT.
- Task or prompt summary.
- Files influenced.
- Human verification performed.
- Changes made after review.

## Safe prompting rules

- Use only synthetic or de-identified sample data.
- Never include credentials, API keys, customer names, account numbers or production health data.
- Do not ask AI to make a medical diagnosis or actuarial premium decision.
- Treat AI output as an untrusted draft.
- Validate joins, calculations and business rules independently.
- Preserve an explainable reason for each recommendation.

## Suggested Copilot prompts

```text
Create a Pandas function that validates required columns and raises a clear error. Add type hints and tests.
```

```text
Aggregate encounters to one row per patient with total cost, payer coverage, emergency visits and inpatient visits. Prevent division by zero and explain the output grain.
```

```text
Review this merge for one-to-many or many-to-many risk. Suggest Pandas validate= settings and reconciliation checks.
```

```text
Write unit tests for score boundaries and missing-value handling. Do not change the business thresholds.
```
