#!/usr/bin/env bash
# Assemble the low-res motion preview (every 2nd frame) with the VO and shot labels.
# usage: bash assemble_preview.sh v2
set -e
cd "$(dirname "$0")"
V="${1:-v2}"
VO="../repo/ai-nxtlvl-studio-9x16/assets/audio/vo.mp3"
LIST="list_${V}_$$.txt"
{ for f in preview/f_*.png; do printf "file '%s'
duration 0.0833333
" "$f"; done; } > "$LIST"
FONT="label.ttf"
tag() { printf "drawtext=fontfile=%s:text='%s':x=(w-tw)/2:y=170:fontsize=44:fontcolor=white:enable='between(t,%s,%s)'" "$FONT" "$3" "$1" "$2"; }
DT="$(tag 3.40 5.06 '[ 2D flat star - HyperFrames ]'),$(tag 15.54 20.88 '1. Movement'),$(tag 20.88 26.06 '2. Light'),$(tag 26.06 30.38 '3. Camera'),$(tag 30.38 34.42 '4. Sound'),$(tag 34.42 41.5 '[ receipts panel - HyperFrames ]'),$(tag 44.46 48 'Comment STUDIO')"
ffmpeg -v error -y -f concat -safe 0 -i "$LIST" -i "$VO" \
  -vf "fps=24,scale=720:1280:flags=lanczos,noise=alls=7:allf=t,$DT,format=yuv420p" \
  -c:v libx264 -b:v 6M -maxrate 8M -bufsize 12M -preset medium -c:a aac -b:a 160k -t 48 "studio_motion_preview_$V.mp4"
ffmpeg -v error -y -ss 41.5 -t 3.0 -i "studio_motion_preview_$V.mp4" -vf "fps=8,scale=135:240,tile=12x2" -frames:v 1 "strip_final_$V.png"
ffmpeg -v error -y -ss 34.5 -t 7 -i "studio_motion_preview_$V.mp4" -vf "fps=1,scale=135:240,tile=7x1" -frames:v 1 "strip_receipts_$V.png"
ls -la "studio_motion_preview_$V.mp4"
