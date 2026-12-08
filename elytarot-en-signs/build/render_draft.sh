#!/usr/bin/env bash
# Ely Tarot "Signs" (English) draft renders for approval: full (76 s) and cut30 (28 s), each 9:16 and 16:9.
# Each pass regenerates index.html for that version (build/make.py), so the four renders run one after another.
# Run detached, on its own line:  setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1
mkdir -p renders
LOG=renders/draft.log; : > "$LOG"
for V in ${VERSIONS:-cut30-9x16 cut30-16x9 full-9x16 full-16x9}; do
  python3 build/make.py "$V" >> "$LOG" 2>&1 || exit 1
  OUT=renders/preview_elytarot_en-signs_${V}_v1.mp4
  echo "== $V $(date +%T)" >> "$LOG"
  npx --yes hyperframes@0.9.93 render --quality draft -w 3 -o "$OUT" >> "$LOG" 2>&1
  RC=$?
  echo "EXIT $V $RC $(date +%T)" >> "$LOG"
  [ $RC -eq 0 ] || exit $RC
  ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "$OUT" >> "$LOG" 2>&1
done
python3 build/make.py full-9x16 >> "$LOG" 2>&1
echo "ALL DONE $(date +%T)" >> "$LOG"
