#!/usr/bin/env bash
# Delivery render, fully detached (see CLAUDE.md), then a cover frame. Usage: build/render_final.sh [log dir]
set -u
cd "$(dirname "$0")/.."
LOG="${1:-/tmp/dmz-final}"; mkdir -p "$LOG" renders; rm -f "$LOG/DONE" "$LOG/FAILED"
OUT=renders/nxtlvl_dmz-dora-broll_youtube_16x9_v2.mp4
setsid nohup bash -c "HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1 npx hyperframes@0.10.46 render --quality delivery --fps 30 --workers 4 --output '$OUT' < <(sleep infinity) > '$LOG/render.log' 2>&1 && ffmpeg -y -loglevel error -ss 2.9 -i '$OUT' -frames:v 1 '${OUT%.mp4}_cover.png' && touch '$LOG/DONE' || touch '$LOG/FAILED'" > /dev/null 2>&1 &
echo "started, log: $LOG/render.log"
