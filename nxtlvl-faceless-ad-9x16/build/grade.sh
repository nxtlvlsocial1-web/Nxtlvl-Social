#!/bin/bash
# Grade + glow for the 3D film. Usage: bash build/grade.sh <film from the laptop> ; writes assets/video/film.mp4
cd "$(dirname "$0")/.."; T=$(mktemp -d); mkdir -p assets/video
part(){ # offset, length, name. The overhead rangoli, our reels and the end card are lifted a little
  L="eq=eval=frame:gamma='1+0.06+0.24*between(t+$1,7.499,8.25)+0.16*between(t+$1,13.45,16.49)+0.20*clip((t+$1-23.3)/0.5,0,1)'"
  ffmpeg -v error -y -ss $1 -t $2 -i "$IN" -vf "$L,$(cat build/grade.txt),format=gbrp,split[a][b];[b]curves=all='0/0 0.62/0 1/1',gblur=sigma=14[c];[a][c]blend=all_mode=screen:all_opacity=.5,format=yuv420p" -c:v libx264 -preset fast -threads 2 -crf 14 -g 15 -an $T/$3.mp4; }
IN=$(realpath "$OLDPWD/$1" 2>/dev/null || realpath "$1"); part 0 14 a & part 14 14 b & wait
printf "file $T/a.mp4\nfile $T/b.mp4\n" > $T/l.txt; ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -c copy -movflags +faststart assets/video/film.mp4
