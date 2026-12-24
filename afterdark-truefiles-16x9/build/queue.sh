#!/bin/bash
# queue.sh <cut> <cut> ...: the render queue for new true files, e.g. truce_tall truce agatha_tall agatha. A cut is a story's
# portrait cut (<key>_tall, for the part series) or its 16:9 long-form (<key>). A story joins the queue when its builder marks
# it out/<key>/READY (script, shots, sound and part titles checked). One render at a time, in the order given. As each finishes, the parts
# (build/parts.py <key> all) or the long-form (build/assemble.py <key>) are assembled. Stops when every story is done.
# Run detached (setsid nohup, held-open input). SHARDS (default 3) sets the Chromium shards per render. Log: out/queue.log
cd "$(dirname "$0")/.."
CUTS="$*"; KEYS=$(for c in $CUTS; do echo ${c%_tall}; done | awk '!s[$0]++' | tr '\n' ' '); SH=${SHARDS:-3}
need() { python3 -c "import json;t=json.load(open('out/$1/timeline.json'));print(round(t['duration']*24))"; }
have() { ls out/$1/frames 2>/dev/null | grep -c '^f.*[0-9]\.jpg$'; }
busy() { pgrep -f "frames.mjs frames ($(echo $KEYS | tr ' ' '|')) " >/dev/null; }
while true; do
  if ! busy; then
    for c in $CUTS; do
      k=${c%_tall}
      [ -f out/$k/READY ] && [ -f out/$c/timeline.json ] || continue
      if [ "$(have $c)" -lt "$(need $c)" ]; then
        echo "$(date -u +%H:%M) render $c ($(have $c)/$(need $c) frames, $SH shards)"; bash build/render.sh $k $c $SH; break
      fi
    done
  fi
  left=0
  for k in $KEYS; do
    [ -f out/$k/READY ] || { left=1; continue; }
    if [ "$(have ${k}_tall)" -ge "$(need ${k}_tall)" ]; then
      n=$(python3 -c "import json;print(len(json.load(open('stories/${k}_parts.json'))['titles']))")
      if [ $(ls renders/parts/nxtlvl_afterdark-$k-part*_reels_9x16.mp4 2>/dev/null | wc -l) -lt $n ]; then
        echo "$(date -u +%H:%M) parts $k"; python3 build/parts.py $k all 2>&1 | grep -v "^$"
      fi
    else left=1; fi
    if [ "$(have $k)" -ge "$(need $k)" ]; then
      if [ ! -f renders/nxtlvl_afterdark-${k}_youtube_16x9.mp4 ]; then
        echo "$(date -u +%H:%M) long-form $k"; python3 build/assemble.py $k 2>&1 | tail -2
      fi
    else left=1; fi
  done
  [ $left = 0 ] && { echo "$(date -u +%H:%M) queue done"; break; }
  sleep 90
done
