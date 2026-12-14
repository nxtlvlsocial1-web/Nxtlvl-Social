#!/bin/bash
# Cuts the raw clips into one 1080x1920 30fps bed (11.0 s). Usage: bash build/bed.sh <folder-with-raw-clips>
set -e
U="$1"; O=assets/video; T=$(mktemp -d)
E="-an -r 30 -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p"
S="scale=1080:1920:flags=lanczos,setsar=1,unsharp=5:5:0.6"
# A: sign pan (crop window slides left to right across THE BURGER CLUB)
ffmpeg -v error -y -ss 0.1 -t 2.0 -i $U/3da252b2*.mp4 -vf "crop=607:1080:'1313*min(t/1.9,1)':0,$S" $E $T/a.mp4
# B: round logo sign
ffmpeg -v error -y -ss 1.5 -t 1.8 -i $U/4e86d229*.mp4 -vf "crop=607:1080:1233:0,$S" $E $T/b.mp4
# C: outdoor seating
ffmpeg -v error -y -ss 0.5 -t 1.5 -i $U/8a0031fd*.mp4 -vf "crop=607:1080:656:0,$S" $E $T/c.mp4
# D: straw into the cold coffee   E: finished drink
ffmpeg -v error -y -ss 22.5 -t 3.5 -i $U/e286c6f3*.mp4 -vf "crop=iw:iw*16/9,$S" $E $T/d.mp4
ffmpeg -v error -y -ss 30.3 -t 2.2 -i $U/e286c6f3*.mp4 -vf "crop=iw:iw*16/9,$S" $E $T/e.mp4
printf "file '%s'\n" $T/a.mp4 $T/b.mp4 $T/c.mp4 $T/d.mp4 $T/e.mp4 > $T/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -c copy -movflags +faststart $O/bed.mp4
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of default=nw=1 $O/bed.mp4
