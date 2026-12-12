#!/usr/bin/env bash
# Ely Tarot Christmas x6: draft renders for approval, one after another (each pass regenerates index.html via build/make.py).
# Run detached, on its own line:  setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1
mkdir -p renders
LOG=renders/draft.log; : > "$LOG"
for V in ${VERSIONS:-ep1 ep2 ep3 ep4 ep5 ep6}; do
  python3 build/make.py "$V" >> "$LOG" 2>&1 || exit 1
  OUT=renders/preview_elytarot_xmas-${V}_reels_9x16_v1.mp4
  echo "== $V $(date +%T)" >> "$LOG"
  npx --yes hyperframes@0.9.93 render --quality draft -w 3 -o "$OUT" >> "$LOG" 2>&1
  RC=$?
  echo "EXIT $V $RC $(date +%T)" >> "$LOG"
  [ $RC -eq 0 ] || exit $RC
  ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "$OUT" >> "$LOG" 2>&1
done
python3 build/make.py ep1 >> "$LOG" 2>&1
echo "ALL DONE $(date +%T)" >> "$LOG"
