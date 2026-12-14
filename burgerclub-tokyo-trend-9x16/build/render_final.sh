#!/bin/bash
# Final render. Run detached: setsid nohup bash build/render_final.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
rm -f renders/final.done renders/final.fail
if npx --yes hyperframes@0.10.43 render --quality delivery --output renders/burgerclub_tokyo-trend_reels_9x16_v1.mp4 > renders/final.log 2>&1; then
  touch renders/final.done
else
  touch renders/final.fail
fi
