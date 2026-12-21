#!/usr/bin/env bash
# Frame strip of a rendered reel: build/strip.sh <mp4> <out.jpg>
IN=$1; OUT=$2; T=$(mktemp -d)
i=0; for s in 1 4 7 9.5 11 13 16 19 22 25 27 29.5; do
  ffmpeg -v error -ss $s -i "$IN" -frames:v 1 -vf scale=180:320 "$T/f$(printf %02d $i).png"; i=$((i+1)); done
ffmpeg -v error -y -pattern_type glob -i "$T/f*.png" -vf tile=6x2 -frames:v 1 "$OUT"; rm -r "$T"
