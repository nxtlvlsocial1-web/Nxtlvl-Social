#!/bin/bash
# Render lemon-waitlist-9x16 fully detached, then the final encode (H.264 + AAC, 1080x1920, 30 fps, -14 LUFS).
# Usage (from anywhere):   bash build/render.sh draft|delivery <out-name>
# Launch detached:         setsid nohup bash build/render.sh draft iamlemon_waitlist_reels_9x16_draft1 > /dev/null 2>&1 < /dev/null &
# Writes renders/<out-name>.mp4, renders/<out-name>.log and renders/<out-name>.status (DONE / FAILED).
cd "$(dirname "$0")/.." || exit 1
Q=${1:-draft}; NAME=${2:-reel}; S=renders; mkdir -p $S
rm -f $S/$NAME.raw.mp4 $S/$NAME.mp4 $S/$NAME.status
python3 build/mix.py > $S/$NAME.log 2>&1 || { echo FAILED > $S/$NAME.status; exit 1; }
if HYPERFRAMES_RENDER_DETACHED=1 HYPERFRAMES_NO_TELEMETRY=1 npx --yes hyperframes@0.10.4 render "$PWD" --quality $Q --fps 30 -o $S/$NAME.raw.mp4 < <(sleep infinity) >> $S/$NAME.log 2>&1 \
  && ffmpeg -v error -y -i $S/$NAME.raw.mp4 -i assets/audio/mix.wav -map 0:v:0 -map 1:a:0 \
       -c:v libx264 -preset slow -crf 19 -maxrate 14M -bufsize 28M -profile:v high -level 4.2 -pix_fmt yuv420p -r 30 -movflags +faststart \
       -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 -ac 2 -t 33 $S/$NAME.mp4 >> $S/$NAME.log 2>&1; then
  rm -f $S/$NAME.raw.mp4
  echo DONE > $S/$NAME.status
else
  echo FAILED > $S/$NAME.status
fi
