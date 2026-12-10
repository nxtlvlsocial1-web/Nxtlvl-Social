#!/usr/bin/env bash
# v2 picture: only the four stretches where the 3D shots show are rendered again (seg_a..d.html, written by
# build/generate.py) and spliced, frame-exact, into the v1 picture master; then the sound mix. Run detached:
#   setsid nohup bash build/render_v2.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
LOG=renders/v2.log; : > $LOG
for k in ${SEGS:-a b c d}; do
  rm -f renders/seg_$k.mp4
  npx --yes hyperframes@0.8.203 render -c seg_$k.html -w 3 --quality delivery -o renders/seg_$k.mp4 >> $LOG 2>&1 < <(sleep infinity)
  echo "SEG $k EXIT $?" >> $LOG
done
