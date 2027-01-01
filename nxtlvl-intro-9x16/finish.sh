#!/bin/bash
# finish.sh VERSION : frames -> silent film -> sounds on their moments -> final MP4
set -e; cd "$(dirname "$0")"; D=/dev/shm/ir; K=$(ls -d /root/.claude/plugins/synced/*/real-sfx/skills/real-sfx | head -1); mkdir -p $D/mix
[ "$(ls ${FRAMES:-$D/frames} | wc -l)" = 840 ]
ffmpeg -v error -y -framerate 30 -i ${FRAMES:-$D/frames}/%04d.jpg -c:v libx264 -preset medium -crf 17 -maxrate 14M -bufsize 20M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -movflags +faststart $D/picture.mp4
python3 -I cues.py $D/picture.mp4 $D/music28.wav $D/cues.json
python3 $K/scripts/mix.py $D/cues.json --out $D/mix/$1.mp4 --duck --target-lufs -14 | tail -7
