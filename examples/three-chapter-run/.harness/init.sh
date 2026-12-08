#!/bin/sh
# 5-step idempotent startup: verify, lint, rebuild index, show queue.
set -eu
WS="${1:-.}"
echo "1/5 workspace: $WS"
test -f "$WS/AGENTS.md" || { echo "not a novel-workspace (no AGENTS.md)"; exit 1; }
echo "2/5 lint"
novel-harness lint "$WS" || true
echo "3/5 index"
novel-harness index "$WS"
echo "4/5 scene queue"
cat "$WS/.harness/scene_queue.json"
echo "5/5 recent progress"
tail -n 30 "$WS/.harness/progress.txt" 2>/dev/null || true
