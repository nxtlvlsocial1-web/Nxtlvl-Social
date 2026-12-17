#!/usr/bin/env bash
# Ely Tarot Christmas + New Year x5: final renders at delivery quality, 1080x1920, one after another (finals pre-approved by the agency).
# VER names the output version (default v1), e.g. VERSIONS="ny1 ny2 ny3" VER=v2 for the branded card back.
# Each pass regenerates index.html via build/make.py. Run detached, on its own line:
#   setsid nohup bash build/render_final.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1
mkdir -p renders
LOG=renders/final.log; : > "$LOG"
for V in ${VERSIONS:-ny1 ny2 ny3 ny4 ny5}; do
  python3 build/make.py "$V" >> "$LOG" 2>&1 || exit 1
  OUT=renders/elytarot_newyear-${V}_reels_9x16_${VER:-v1}.mp4
  echo "== $V $(date +%T)" >> "$LOG"
  npx --yes hyperframes@0.9.93 render --quality delivery -w 3 -o "$OUT" >> "$LOG" 2>&1
  RC=$?
  echo "EXIT $V $RC $(date +%T)" >> "$LOG"
  [ $RC -eq 0 ] || exit $RC
  ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "$OUT" >> "$LOG" 2>&1
done
python3 build/make.py ny1 >> "$LOG" 2>&1
echo "ALL DONE $(date +%T)" >> "$LOG"
