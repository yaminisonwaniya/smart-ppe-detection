#!/usr/bin/env bash
# macOS (Apple Silicon) setup. Run from anywhere: bash setup.sh
set -euo pipefail
cd "$(dirname "$0")"

if [ "$(uname -s)" != "Darwin" ]; then
  echo "This script is for macOS. See README.md."
  exit 1
fi
if [ "$(uname -m)" != "arm64" ]; then
  if [ "$(sysctl -n hw.optional.arm64 2>/dev/null || echo 0)" = "1" ]; then
    echo "Apple Silicon Mac, but this Terminal runs under Rosetta. Turn off 'Open using Rosetta' and retry."
  else
    echo "Intel Mac detected. These requirements target Apple Silicon. Stop and ask for an Intel setup."
  fi
  exit 1
fi
if ! command -v python3.11 >/dev/null 2>&1; then
  echo "Python 3.11 not found. Install it with: brew install python@3.11"
  exit 1
fi

python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip freeze > requirements-lock.txt
python scripts/check_env.py
python -m pytest -q
