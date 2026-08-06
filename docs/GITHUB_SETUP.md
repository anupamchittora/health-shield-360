# GitHub repository setup for three members

## Create the remote repository

One team member creates a new private GitHub repository named:

```text
hsbc-healthshield-360
```

Do not initialise it with another README, `.gitignore` or licence because those files already exist in this project.

## Upload this project

### Windows PowerShell

```powershell
cd path\to\hsbc-healthshield-360
git init
git add .
git commit -m "chore: initialise HealthShield 360 analytics repository"
git branch -M main
git remote add origin https://github.com/<organisation-or-user>/hsbc-healthshield-360.git
git push -u origin main

git checkout -b develop
git push -u origin develop
```

## Add collaborators

In the repository, open **Settings → Collaborators and teams**, then add all three members with write access.

Replace the placeholder usernames in `.github/CODEOWNERS.example`, rename it to `.github/CODEOWNERS`, commit it, and push it.

## Protect branches

Protect both `main` and `develop`:

- Require a pull request before merging.
- Require at least one approval.
- Require the `Python tests` status check.
- Require conversations to be resolved.
- Block force pushes and deletions.

Use `develop` as the default working branch. Keep `main` for presentation-ready releases.

## Create the three working branches

```bash
git checkout develop
git pull

git checkout -b feature/member1-data-quality
git push -u origin feature/member1-data-quality

git checkout develop
git checkout -b feature/member2-claims-utilisation
git push -u origin feature/member2-claims-utilisation

git checkout develop
git checkout -b feature/member3-risk-benefits
git push -u origin feature/member3-risk-benefits
```

Each person then checks out only their branch.

## Suggested GitHub project board

Create a board with these columns:

```text
Backlog → Ready → In Progress → Review → Done
```

Convert the tasks in `docs/PROJECT_BACKLOG.md` into issues. Assign one owner and one reviewer to every issue.

## Merge order

1. Member 1 merges patient/payer features into `develop`.
2. Member 2 updates from `develop`, resolves integration changes, and merges claims/utilisation features.
3. Member 3 updates from `develop` and merges risk/recommendation features.
4. The team runs the integration notebook and pipeline.
5. Open a final release PR from `develop` to `main`.
