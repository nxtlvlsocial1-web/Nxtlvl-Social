#!/bin/bash
# pipeline.sh: renders each true file's portrait cut in turn (out/<key>_tall) and assembles every part series part whose
# frames are on disk (build/parts.py <key> all). Run detached; it loops until every part exists. Log: out/pipeline.log
cd "$(dirname "$0")/.."
KEYS="earhart dyatlov flight19 roanoke tunguska dbcooper"
need() { python3 -c "import json;t=json.load(open('out/$1_tall/timeline.json'));print(round(t['duration']*24))"; }
while true; do
  if ! pgrep -f "frames.mjs frames (earhart|dyatlov|flight19|roanoke|tunguska|dbcooper|flannan|mary)" >/dev/null; then   # true-file renders only
    for k in $KEYS; do
      [ -f out/${k}_tall/STOP ] && continue
      have=$(ls out/${k}_tall/frames 2>/dev/null | grep -c jpg)
      if [ "$have" -lt "$(need $k)" ]; then echo "$(date -u +%H:%M) render $k ($have done)"; bash build/render.sh $k ${k}_tall 3; break; fi
    done
  fi
  left=0
  for k in $KEYS; do
    python3 build/parts.py $k all 2>&1 | grep -v "^$"
    n=$(python3 -c "import json;print(len(json.load(open('stories/${k}_parts.json'))['titles']))")
    [ $(ls renders/parts/nxtlvl_afterdark-$k-part*_reels_9x16.mp4 2>/dev/null | wc -l) -lt $n ] && left=1
  done
  [ $left = 0 ] && { echo "$(date -u +%H:%M) all parts done"; break; }
  sleep 90
done
