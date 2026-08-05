#!/usr/bin/env bash
set -euo pipefail

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo "Environment ready. Next: python scripts/prepare_data.py --source <zip-or-folder>"
