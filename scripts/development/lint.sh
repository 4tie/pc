#!/usr/bin/env bash
# Run Ruff linter and format checker.
set -euo pipefail

echo "Running Ruff lint..."
ruff check src tests

echo "Running Ruff format check..."
ruff format --check src tests

echo "Ruff passed."
