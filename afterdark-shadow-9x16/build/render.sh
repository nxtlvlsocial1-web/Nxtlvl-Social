#!/bin/bash
# render.sh <quality> <output>: renders this project fully detached (see CLAUDE.md), then writes DONE or FAILED to the status file
cd /home/user/Nxtlvl-Social/afterdark-shadow-9x16 || exit 1
Q=${1:-draft}; OUT=${2:-renders/preview.mp4}
S=/tmp/claude-0/s/735060431646/scratchpad/render; mkdir -p $S
rm -f "$OUT" $S/render.status
if HYPERFRAMES_RENDER_DETACHED=1 HYPERFRAMES_NO_TELEMETRY=1 npx --yes hyperframes@0.10.58 render "$PWD" --quality "$Q" --workers 4 --fps 30 -o "$OUT" < <(sleep infinity) > $S/render.log 2>&1; then
  echo DONE > $S/render.status
else
  echo FAILED > $S/render.status
fi
