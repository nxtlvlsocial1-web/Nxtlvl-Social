#!/bin/bash
# Draft preview render. Run detached: setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
rm -f renders/draft.done renders/draft.fail
if npx --yes hyperframes@0.10.43 render --quality draft --output renders/burgerclub_tokyo-trend_reels_9x16_preview.mp4 > renders/draft.log 2>&1; then
  touch renders/draft.done
else
  touch renders/draft.fail
fi
