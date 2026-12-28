#!/bin/bash
# overlay/text and overlay/cards (from overlay.cjs) -> plan/overlay.mkv, plan/cards.mkv: colour on top, transparency below
set -e
SPLIT="format=rgba,split[a][b];[a]format=gbrp[c];[b]alphaextract,format=gbrp[d];[c][d]vstack"
ffmpeg -y -v error -framerate 30 -i overlay/text/o_%04d.png -vf "$SPLIT" -c:v libx264rgb -preset medium -crf 0 -pix_fmt bgr24 plan/overlay.mkv &
ffmpeg -y -v error -framerate 30 -start_number 179 -i overlay/cards/o_%04d.png -vf "$SPLIT" -c:v libx264rgb -preset medium -crf 6 -pix_fmt bgr24 plan/cards.mkv &
wait; ls -la plan/*.mkv
