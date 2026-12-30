#!/bin/sh
# Plotloom plug-and-play install into the current project.
# Usage: ./install.sh [claude|codex|agents|all]
set -eu
TARGET="${1:-all}"
if ! command -v plotloom >/dev/null 2>&1; then
  echo "Plotloom CLI missing. From the source checkout, run python -m pip install ." >&2
  echo "Activate that Python environment before running this script." >&2
  exit 1
fi
plotloom install . --target "$TARGET"
echo "Done. Restart your agent session, then invoke the plotloom skill."
