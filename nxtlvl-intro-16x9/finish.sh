#!/bin/bash
# finish.sh VERSION [sound] : frames -> silent film -> sounds on their moments -> final MP4. With "sound" the picture is not made again
set -e; cd "$(dirname "$0")"; D=/dev/shm/ir; F=${FRAMES:-$D/frames}; K=$(ls -d /root/.claude/plugins/synced/*/real-sfx/skills/real-sfx | head -1); mkdir -p $D/mix
if [ "$2" != sound ]; then [ "$(ls $F | wc -l)" = 3600 ]; ffmpeg -v error -y -framerate 60 -i $F/%04d.jpg -c:v libx264 -preset medium -crf 15 -maxrate 17M -bufsize 30M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -movflags +faststart $D/picture.mp4; fi
python3 -I cues.py $D/picture.mp4 "$PWD/sound/music60.wav" $D/cues.json
python3 $K/scripts/mix.py $D/cues.json --out $D/mix/$1.mp4 --duck --target-lufs -14 | tail -9
