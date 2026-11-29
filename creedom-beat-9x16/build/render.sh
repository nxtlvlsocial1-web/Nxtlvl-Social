#!/usr/bin/env bash
# HyperFrames render (silent) -> mux the licensed music bed -> H.264 under 100 MB.
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1
mkdir -p renders && rm -f renders/master.mp4
npx --yes hyperframes@0.8.203 render --quality delivery --fps 42 -w 3 -o renders/master.mp4 > renders/render.log 2>&1 || { echo "RENDER FAILED"; exit 1; }
ffmpeg -y -v error -i renders/master.mp4 -i assets/music/bgm.m4a -map 0:v -map 1:a -c:v libx264 -preset slow -crf 18 -maxrate 16M -bufsize 32M \
  -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart renders/creedom_beat-explainer_reels_9x16_v2_42fps.mp4
ls -la renders/
