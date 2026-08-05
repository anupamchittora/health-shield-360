#!/usr/bin/env bash
set -euo pipefail

if [[ -d .git ]]; then
  echo "A Git repository already exists here. No changes made."
  exit 0
fi

git init
git add .
git commit -m "chore: initialise HealthShield 360 analytics repository"
git branch -M main
git checkout -b develop

echo "Local repository initialised with main and develop branches."
echo "Next, add the remote and push using docs/GITHUB_SETUP.md."
