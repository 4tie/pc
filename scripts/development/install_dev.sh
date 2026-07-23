#!/usr/bin/env bash
# Install the package in editable mode with all development dependencies.
set -euo pipefail

pip install -e ".[dev]"
echo "Development dependencies installed."
