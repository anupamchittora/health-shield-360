$ErrorActionPreference = "Stop"

if (Test-Path ".git") {
    Write-Host "A Git repository already exists here. No changes made."
    exit 0
}

git init
git add .
git commit -m "chore: initialise HealthShield 360 analytics repository"
git branch -M main
git checkout -b develop

Write-Host "Local repository initialised with main and develop branches."
Write-Host "Next, add the remote and push using docs/GITHUB_SETUP.md."
