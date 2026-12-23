#!/bin/bash
# assemble.sh FRAMES_DIR FPS OUT.mp4 [WIDTHxHEIGHT]: frames plus the names and the logo, looping cleanly
set -e; D=$(cd "$(dirname "$0")" && pwd); O=$D/assets/overlays; SZ=${4:-1080x1920}; W=${SZ%x*}; H=${SZ#*x}
f() { echo "[$1:v]scale=$W:$H,format=rgba,fade=in:st=$2:d=0$4:alpha=1,fade=out:st=$3:d=0$5:alpha=1[o$1]"; }
ffmpeg -v error -y -framerate "$2" -pattern_type glob -i "$1/*.png" -loop 1 -t 9 -i "$O/muse.png" -loop 1 -t 9 -i "$O/duo.png" -loop 1 -t 9 -i "$O/logo.png" -filter_complex \
"[0:v]scale=$W:$H:flags=lanczos,fps=30[b];$(f 1 2.7 3.85 .5 .3);$(f 2 5.45 6.3 .35 .28);$(f 3 7.65 8.72 .4 .26);[b][o1]overlay=shortest=1[x];[x][o2]overlay=shortest=1[y];[y][o3]overlay=shortest=1,format=yuv420p[v]" \
-map "[v]" -t 9 -r 30 -c:v libx264 -crf 15 -preset slow -movflags +faststart "$3"
