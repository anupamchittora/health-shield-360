# Three-person GitHub workflow

## Initial repository setup by team lead

```bash
git init
git add .
git commit -m "chore: initialise HealthShield 360 analytics repository"
git branch -M main
git remote add origin <repository-url>
git push -u origin main

git checkout -b develop
git push -u origin develop
```

Protect `main` and `develop` in GitHub settings. Require at least one pull-request approval and successful tests.

## Member branches

```bash
# Member 1
git checkout develop
git pull
git checkout -b feature/member1-data-quality

# Member 2
git checkout develop
git pull
git checkout -b feature/member2-claims-utilisation

# Member 3
git checkout develop
git pull
git checkout -b feature/member3-risk-benefits
```

Each member commits only their notebook, owned source modules, tests and documentation. Generated CSVs are not committed.

## Daily synchronisation

```bash
git checkout develop
git pull origin develop
git checkout <your-feature-branch>
git merge develop
```

Resolve conflicts locally, rerun tests, then push the feature branch.

## Pull request sequence

1. Member 1 opens PR into `develop` after patient/payer output is stable.
2. Member 2 opens PR after claims/utilisation output is stable.
3. Member 3 opens PR after risk/recommendation output is stable.
4. The team runs notebook 04 and `scripts/run_pipeline.py` on `develop`.
5. Final PR from `develop` into `main` includes Power BI screenshots, metrics and limitations.

## Ownership matrix

| Asset | Member 1 | Member 2 | Member 3 |
|---|---:|---:|---:|
| `01_member1_*` | Owner | Reviewer | Reviewer |
| `02_member2_*` | Reviewer | Owner | Reviewer |
| `03_member3_*` | Reviewer | Reviewer | Owner |
| `04_team_integration_*` | Contributor | Contributor | Contributor |
| `src/data_quality.py` | Owner | Reviewer | Reviewer |
| `src/features.py` | Contributor | Owner | Contributor |
| `src/scoring.py` | Reviewer | Reviewer | Owner |
| Power BI model | Reviewer | Contributor | Owner |

## Suggested first sprint

### Day 1
- Repository setup, environment and raw-data validation.
- Agree final grain: one row per patient.
- Agree score assumptions and ethical boundaries.

### Day 2
- Member-level cleaning and feature development.
- Add tests for dates, duplicate handling, aggregations and scoring.

### Day 3
- Integration, reconciliation and Power BI star-schema export.
- Validate totals against source files.

### Day 4
- Dashboard, business story, limitations and final presentation.
