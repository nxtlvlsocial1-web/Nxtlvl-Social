#!/usr/bin/env bash
# Ely Tarot 2027 x6 (problem -> Ely Tarot): renders at delivery quality, 1080x1920, one after another.
# VER names the output version (default draft1); render finals only after the preview is approved.
# e.g. VERSIONS="job house" VER=v1
# Each pass regenerates index.html via build/make.py. Run detached, on its own line:
#   setsid nohup bash build/render_final.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1
mkdir -p renders
LOG=renders/final.log; : > "$LOG"
for V in ${VERSIONS:-preg job house marry reunion pressure}; do
  python3 build/make.py "$V" >> "$LOG" 2>&1 || exit 1
  OUT=renders/elytarot_2027-${V}_reels_9x16_${VER:-draft1}.mp4
  echo "== $V $(date +%T)" >> "$LOG"
  npx --yes hyperframes@0.9.93 render --quality delivery -w 3 -o "$OUT" >> "$LOG" 2>&1
  RC=$?
  echo "EXIT $V $RC $(date +%T)" >> "$LOG"
  [ $RC -eq 0 ] || exit $RC
  ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "$OUT" >> "$LOG" 2>&1
done
python3 build/make.py preg >> "$LOG" 2>&1
echo "ALL DONE $(date +%T)" >> "$LOG"
