#!/bin/bash
# draws the new frames of the 60 second film: 0-944 (opening, logos) and 3370-3599 (end card)
cd "$(dirname "$0")"; D=/dev/shm/ir; L=$D/draw60.log; echo start > $L; g() { node shoot.mjs $D/f3 $1 $2 $3 | grep -v GPU >> $L; }
(g 0 200 8; g 840 945 6) & (g 200 530 6; g 3370 3430 6) & (g 530 840 6; g 3430 3600 6) & wait; echo "frames $(ls $D/f3 | wc -l)" >> $L; echo done > $D/draw60.done
