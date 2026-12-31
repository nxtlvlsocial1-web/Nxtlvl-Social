#!/usr/bin/env bash
# Ely Tarot ₹21 offer Meta ad (3D studio): render at delivery quality, 1080x1920, 39 s. VER names the output (default draft1).
# Run detached:  setsid nohup bash build/render.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1
mkdir -p renders
LOG=renders/render.log; : > "$LOG"
python3 build/glyphs.py >> "$LOG" 2>&1 || exit 1
python3 build/make.py >> "$LOG" 2>&1 || exit 1
python3 build/mix_audio.py ad38 >> "$LOG" 2>&1 || exit 1
OUT=renders/elytarot_offer21_meta-ad-39s-3d_hi_9x16_${VER:-draft1}.mp4
echo "== start $(date +%T)" >> "$LOG"
npx --yes hyperframes@0.9.93 render --quality delivery -w 3 -o "$OUT" >> "$LOG" 2>&1
RC=$?
echo "EXIT $RC $(date +%T)" >> "$LOG"
[ $RC -eq 0 ] || exit $RC
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "$OUT" >> "$LOG" 2>&1
echo "ALL DONE $(date +%T)" >> "$LOG"
