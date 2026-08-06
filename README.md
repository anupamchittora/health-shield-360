# HSBC HealthShield 360

**Protection Gap, Healthcare Cost and Next-Best-Benefit Analytics using Pandas and Power BI**

<<<<<<< HEAD
This repository is a three-person analytics project built on the Synthea synthetic healthcare dataset. It transforms patient, payer, claim, encounter, condition and observation data into an explainable customer-protection profile and a suggested insurance or wellness benefit category.

> This is an educational analytics prototype. It does not diagnose patients, calculate an actuarial premium, or make lending decisions. Health data must be used only with explicit consent and appropriate governance.

## Dataset used in this version

The November 2021 Synthea archive supplied for this project contains:

- **1,163 total synthetic patient records**
- **1,000 living synthetic patients** at the dataset reference date
- **163 deceased historical records**
- **18 related CSV files**
- **1,835,567 source rows**

Although the archive is commonly described as a 1,000-patient dataset, `patients.csv` contains 1,163 rows because it includes 1,000 living patients plus deceased historical records.

Important schema changes from the earlier 108-patient sample are handled by the project:

- `payer_transitions.csv` uses `START_YEAR`, `END_YEAR` and `OWNERSHIP`.
- `patients.csv` does not contain `INCOME`.
- Household income is derived from the latest matching social-needs observation when available.
- The analysis reference date comes from the latest clinical/observation activity, not a future policy end date.

=======
This repository is a three-person analytics project built on the Synthea synthetic healthcare dataset. It transforms patient, payer, claim, encounter, condition and observation data into an explainable customer protection profile and a suggested insurance or wellness benefit category.

> This is an educational analytics prototype. It does not diagnose patients, calculate an actuarial premium, or make lending decisions. Health data must be used only with explicit consent and appropriate governance.

>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
## Business objective

Create a customer-level `customer_health_360` dataset that helps a bank or insurance-distribution team answer:

<<<<<<< HEAD
- Which customers currently lack active health coverage?
- Which customers have low payer coverage or high out-of-pocket burden?
=======
- Which customers currently lack health coverage?
- Which customers have a high medical financial burden relative to income?
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
- Who may benefit from essential cover, comprehensive cover, super top-up protection, chronic-care support, or preventive wellness benefits?
- Which transparent factors drove each recommendation?

## Repository structure

```text
hsbc-healthshield-360/
├── data/
│   ├── raw/            # Original CSVs; ignored by Git
│   ├── interim/        # Cleaned member-level intermediate files
│   ├── processed/      # Integrated analytical tables
│   └── powerbi/        # Star-schema CSV exports for Power BI
├── notebooks/
│   ├── 00_project_orientation.ipynb
│   ├── 01_member1_data_quality_patient_payer.ipynb
│   ├── 02_member2_claims_utilisation.ipynb
│   ├── 03_member3_risk_benefit_recommendation.ipynb
│   └── 04_team_integration_powerbi_export.ipynb
├── src/                # Reusable Pandas functions
├── scripts/            # Setup and pipeline commands
├── tests/              # Unit tests
├── docs/               # Workflow, dictionary, architecture and GenAI log
<<<<<<< HEAD
└── reports/            # Data-quality and validation reports
=======
└── reports/            # Data-quality reports and figures
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
```

## Team ownership

| Member | Primary branch | Main responsibility | Main output |
|---|---|---|---|
<<<<<<< HEAD
| Member 1 | `feature/member1-data-quality` | Data inventory, patient profile, observed income, payers and policy transitions | `patient_payer_features.csv` |
| Member 2 | `feature/member2-claims-utilisation` | Encounters, claims, claim transactions and cost features | `claims_utilisation_features.csv` |
| Member 3 | `feature/member3-risk-benefits` | Clinical flags, observations, health-support score and rule review | `risk_benefit_features.csv` |
| Whole team | `develop` | Integration, full scoring, Power BI exports and final review | `customer_health_360.csv` |

See [`docs/TEAM_WORKFLOW.md`](docs/TEAM_WORKFLOW.md) for the collaboration process.
=======
| Member 1 | `feature/member1-data-quality` | Data inventory, cleaning, patients, payers and policy transitions | `patient_payer_features.csv` |
| Member 2 | `feature/member2-claims-utilisation` | Encounters, claims, claim transactions and cost features | `claims_utilisation_features.csv` |
| Member 3 | `feature/member3-risk-benefits` | Clinical flags, scoring rules, recommendation logic and validation | `risk_benefit_features.csv` |
| Whole team | `develop` | Integration, Power BI exports and final review | `customer_health_360.csv` |

See [`docs/TEAM_WORKFLOW.md`](docs/TEAM_WORKFLOW.md) for the detailed collaboration process.
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0

## 1. Clone and create the environment

### Windows PowerShell

```powershell
git clone <your-repository-url>
<<<<<<< HEAD
cd health-shield-360
=======
cd hsbc-healthshield-360
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS/Linux

```bash
git clone <your-repository-url>
<<<<<<< HEAD
cd health-shield-360
=======
cd hsbc-healthshield-360
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2. Add the Synthea CSV files

<<<<<<< HEAD
Extract or copy the 18 CSV files into `data/raw`:

```powershell
python scripts/prepare_data.py --source "C:\path\to\synthea_sample_data_csv_nov2021.zip"
```

The largest source file is more than GitHub's normal single-file limit. Keep raw and generated CSVs out of Git, or use an approved large-file/data-storage approach. The supplied `.gitignore` excludes them by default.
=======
Do **not** commit raw healthcare files to Git. Copy or extract the 18 CSV files into `data/raw`:

```powershell
python scripts/prepare_data.py --source "C:\path\to\synthea_sample_data_csv_latest.zip"
```

The command also accepts an already-extracted directory.
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0

## 3. Verify setup

```powershell
python scripts/validate_setup.py
pytest
```

<<<<<<< HEAD
The updated project currently contains **12 passing tests**.

## 4. Run notebooks in VS Code or Jupyter

Open the notebooks in this order:

1. `00_project_orientation.ipynb`
2. `01_member1_data_quality_patient_payer.ipynb`
3. `02_member2_claims_utilisation.ipynb`
4. `03_member3_risk_benefit_recommendation.ipynb`
5. `04_team_integration_powerbi_export.ipynb`

Member 3 calculates only the health-support score in their standalone notebook. The protection-gap score and final recommendation are applied after all three member outputs are integrated.

## 5. Run the complete pipeline
=======
## 4. Start Jupyter

```powershell
jupyter lab
```

Open `notebooks/00_project_orientation.ipynb`, then each member works only in their assigned notebook and reusable source files.

## 5. Run the integrated pipeline

After all member outputs are available:
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0

```powershell
python scripts/run_pipeline.py
```

<<<<<<< HEAD
Expected outputs:
=======
Expected final files:
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0

- `data/processed/customer_health_360.csv`
- `data/powerbi/dim_patient.csv`
- `data/powerbi/dim_payer.csv`
- `data/powerbi/dim_organization.csv`
- `data/powerbi/fact_encounter.csv`
- `data/powerbi/fact_claim_transaction.csv`
- `data/powerbi/customer_recommendation.csv`
<<<<<<< HEAD
- `reports/pipeline_validation_summary.md`
- `reports/recommendation_distribution.csv`

## Current validated output

- Customer rows: **1,163**
- Living synthetic patients: **1,000**
- Income available from observations: **911**
- Recommendation segments:
  - Super top-up or hospital protection: **680**
  - Comprehensive cover plus chronic-care support: **160**
  - Essential health protection: **126**
  - Maintain cover and loyalty benefits: **29**
  - Preventive wellness benefits: **5**
  - Deceased historical records excluded: **163**

These counts are produced by prototype rules and must be reviewed before any real business use.
=======

Scoring thresholds and points are externally configurable via `config/scoring_config.json`.
See `docs/SCORING_CALIBRATION.md` for calibration workflow, governance checks and versioning guidance.
>>>>>>> c36a5c6f4f8fb74e5f99947ecaa28dbac928f8b0

## GenAI/Copilot disclosure convention

AI-assisted code must be labelled and reviewed instead of being silently accepted:

```python
# [GENAI-SUGGESTED] Copilot proposed the initial aggregation structure.
# [HUMAN-REVIEWED] Verified join cardinality, null handling and totals against source data.
```

Record material prompts and verification in `docs/GENAI_USAGE_LOG.md`. Never paste personal data, secrets, credentials or production customer data into a public AI tool.

## Definition of done

A pull request is complete only when:

1. Code runs from a clean environment.
2. Joins and row counts are validated.
3. New reusable logic has tests.
4. Output columns are documented.
5. AI-assisted code is disclosed and human-reviewed.
6. No raw data, credentials or notebook checkpoints are committed.
