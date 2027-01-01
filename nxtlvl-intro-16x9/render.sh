#!/bin/bash
# render.sh FOLDER SUB [PROCESSES] : all 2640 frames side by side; finished frames are kept
cd "$(dirname "$0")"; O=$1; P=${3:-3}; mkdir -p $O; rm -f $O.done; N=2640; for i in $(seq 0 $((P-1))); do node shoot.mjs $O $((N*i/P)) $((N*(i+1)/P)) $2 > $O.$i.log 2>&1 & done; wait; echo done > $O.done
