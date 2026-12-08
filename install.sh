#!/bin/sh
# Plotloom plug-and-play install into the current project.
# Usage: ./install.sh [claude|codex|all]
set -eu
TARGET="${1:-all}"
if ! command -v plotloom >/dev/null 2>&1; then
  echo "plotloom CLI not found. Install: pip install plotloom" >&2
  echo "From this repo: pip install -e ." >&2
  exit 1
fi
plotloom install . --target "$TARGET"
echo "Done. Restart your agent session, then invoke the plotloom skill."
