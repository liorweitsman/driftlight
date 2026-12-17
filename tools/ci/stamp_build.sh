#!/usr/bin/env bash
# Writes the commit and date into BuildInfo.STAMP before an export (run by the CI workflows).
set -euo pipefail
stamp="$(git rev-parse --short HEAD) $(date -u +%Y-%m-%d)"
sed -i "s/^const STAMP: String = \".*\"/const STAMP: String = \"${stamp}\"/" scripts/systems/build_info.gd
grep -q "\"${stamp}\"" scripts/systems/build_info.gd
echo "Build stamp: ${stamp}"
