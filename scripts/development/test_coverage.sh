#!/usr/bin/env bash
# Run unit tests with coverage report.
set -euo pipefail

echo "Running tests with coverage..."
pytest tests/unit -m unit \
  --cov=windows_control_center \
  --cov-report=html \
  --cov-report=term-missing

echo "Coverage report written to htmlcov/"
