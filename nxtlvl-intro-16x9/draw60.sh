#!/bin/bash
# draws the new frames of the 60 second film: 0-944 (opening, logos) and 3350-3599 (landing, end card)
cd "$(dirname "$0")"; D=/dev/shm/ir; L=$D/draw60.log; F=$D/f5; mkdir -p $F; echo start > $L; g() { node shoot.mjs $F $1 $2 $3 | grep -v GPU >> $L; }
(g 0 200 8; g 840 945 6; g 3540 3600 6) & (g 200 530 6; g 3350 3400 6) & (g 530 840 6; g 3400 3540 6) & wait; echo "frames $(ls $F | wc -l)" >> $L; echo done > $D/draw60b.done
