#!/usr/bin/env bash
# Draft preview render, fully detached (see CLAUDE.md). Usage: build/render_preview.sh [log dir]
set -u
cd "$(dirname "$0")/.."
LOG="${1:-/tmp/dmz-preview}"; mkdir -p "$LOG" renders; rm -f "$LOG/DONE" "$LOG/FAILED"
OUT=renders/nxtlvl_dmz-dora-broll_youtube_16x9_preview.mp4
setsid nohup bash -c "HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1 npx hyperframes@0.10.46 render --quality draft --fps 30 --workers 4 --output '$OUT' < <(sleep infinity) > '$LOG/render.log' 2>&1 && touch '$LOG/DONE' || touch '$LOG/FAILED'" > /dev/null 2>&1 &
echo "started, log: $LOG/render.log"
