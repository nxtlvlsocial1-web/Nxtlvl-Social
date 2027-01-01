#!/bin/bash
# render.sh FOLDER SUB : all 840 frames, three processes side by side; finished frames are kept
cd "$(dirname "$0")"; O=$1; mkdir -p $O; for r in "0 280" "280 560" "560 840"; do node shoot.mjs $O $r $2 > $O.${r% *}.log 2>&1 & done; wait; echo done > $O.done
