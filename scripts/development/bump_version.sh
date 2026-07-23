#!/usr/bin/env bash
# Bump version number in __init__.py and pyproject.toml
# Usage: ./bump_version.sh major|minor|patch
# Example: ./bump_version.sh patch  (0.1.0 -> 0.1.1)

set -euo pipefail

BUMP_TYPE="${1:-}"
if [[ -z "$BUMP_TYPE" || ! "$BUMP_TYPE" =~ ^(major|minor|patch)$ ]]; then
    echo "Usage: $0 major|minor|patch"
    echo "  major: 0.1.0 -> 1.0.0"
    echo "  minor: 0.1.0 -> 0.2.0"
    echo "  patch: 0.1.0 -> 0.1.1"
    exit 1
fi

INIT_FILE="src/windows_control_center/__init__.py"

# Read current version
CURRENT_VERSION=$(grep -oP '__version__\s*=\s*"\K[^"]+' "$INIT_FILE")
if [[ -z "$CURRENT_VERSION" ]]; then
    echo "ERROR: Could not read version from $INIT_FILE"
    exit 1
fi

echo "Current version: $CURRENT_VERSION"

# Parse and bump
IFS='.' read -r MAJOR MINOR PATCH <<< "$CURRENT_VERSION"
case "$BUMP_TYPE" in
    major) MAJOR=$((MAJOR + 1)); MINOR=0; PATCH=0 ;;
    minor) MINOR=$((MINOR + 1)); PATCH=0 ;;
    patch) PATCH=$((PATCH + 1)) ;;
esac

NEW_VERSION="${MAJOR}.${MINOR}.${PATCH}"
echo "New version: $NEW_VERSION"

# Update __init__.py
sed -i "s/__version__ = .*/__version__ = \"$NEW_VERSION\"/" "$INIT_FILE"
echo "Updated $INIT_FILE"

# Update pyproject.toml
sed -i "0,/^version = .*/s/^version = .*/version = \"$NEW_VERSION\"/" pyproject.toml
echo "Updated pyproject.toml"

echo ""
echo "Version bumped: $CURRENT_VERSION -> $NEW_VERSION"
