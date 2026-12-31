#!/usr/bin/env bash
# Picture (4 parts) then the page with captions and elements. Run detached: RAW=... PY=... setsid nohup bash build/render.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
rm -f renders/master.mp4; : > renders/base.log
for i in 0 1 2 3; do "$PY" build/base.py $i 4 > renders/base$i.log 2>&1 & done; wait
grep -L "PART DONE" renders/base[0-3].log | grep -q . && { echo "BASE FAILED" >> renders/base.log; exit 1; }
printf "file 'p%02d.mp4'\n" 0 1 2 3 > cache/parts/list.txt
ffmpeg -v error -y -f concat -safe 0 -i cache/parts/list.txt -c copy -movflags +faststart assets/video/base.mp4 && echo "BASE DONE" >> renders/base.log
npx --yes hyperframes@0.8.203 render -w 4 --quality delivery -o renders/master.mp4 > renders/final.log 2>&1 < <(sleep infinity)
echo "EXIT $?" >> renders/final.log
