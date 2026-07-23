#!/usr/bin/env bash
# Run mypy in strict mode.
set -euo pipefail

echo "Running mypy..."
mypy src
echo "mypy passed."
