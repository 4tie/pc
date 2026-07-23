#!/usr/bin/env bash
# Run all unit tests.
set -euo pipefail

echo "Running unit tests..."
pytest tests/unit -m unit -v --tb=short
