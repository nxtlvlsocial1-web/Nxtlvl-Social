#!/usr/bin/env bash
# Day 2 concept B render: HyperFrames (silent) -> mux build/mix.py output.
#   bash build/render.sh preview   -> renders/nxtlvl_reset-d02b_reels_9x16_preview.mp4 (draft quality, for approval)
#   bash build/render.sh final     -> renders/nxtlvl_reset-d02b_reels_9x16_v1.mp4 (1080x1920, 30 fps, H.264 ~12 Mbps; audio = mix.m4a copied as-is,
#   AAC 48k 192k: re-encoding it a second time put a +1.4 dBFS click at 0.08 s)
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1
MODE=${1:-preview}
mkdir -p renders && rm -f renders/master.mp4
Q=draft; [ "$MODE" = final ] && Q=delivery
# final: supersampled. Chrome renders at 2x (portrait-4k, deviceScaleFactor 2) into a near-lossless master, then it is
# downscaled with lanczos to 1080x1920: text, 3D edges and glass blur come out sharp instead of soft
EXTRA=""; [ "$MODE" = final ] && EXTRA="--resolution portrait-4k --crf 10"
npx --yes hyperframes@0.8.203 render --quality $Q $EXTRA --fps 30 -w 3 -o renders/master.mp4 > renders/render.log 2>&1 || { echo "RENDER FAILED"; tail -20 renders/render.log; exit 1; }
if [ "$MODE" = final ]; then
  OUT=renders/nxtlvl_reset-d02b_reels_9x16_v1.mp4
  ffmpeg -y -v error -i renders/master.mp4 -i assets/music/mix.m4a -map 0:v -map 1:a -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -preset slow -crf 15 -maxrate 22M -bufsize 44M \
    -profile:v high -pix_fmt yuv420p -r 30 -c:a copy -t $(python3 -c "import json;print(round(json.load(open('plan/words.json'))[-1]['e']+1.5,2))") -movflags +faststart $OUT
else
  OUT=renders/nxtlvl_reset-d02b_reels_9x16_preview.mp4
  ffmpeg -y -v error -i renders/master.mp4 -i assets/music/mix.m4a -map 0:v -map 1:a -c:v libx264 -preset fast -crf 26 \
    -pix_fmt yuv420p -c:a aac -b:a 128k -t $(python3 -c "import json;print(round(json.load(open('plan/words.json'))[-1]['e']+1.5,2))") -movflags +faststart $OUT
fi
ls -la renders/
