#!/bin/bash
# frames -> plate videos (a little grain hides banding in the dark blues). Run from this project folder in Git Bash.
set -e
VF="noise=alls=5:allf=t,format=yuv420p"
enc() { ffmpeg -v error -y -framerate 30 -start_number "$2" -i "plates/$1/f_%05d.jpg" -frames:v "$3" -vf "$VF" -c:v libx264 -preset medium -crf 14 -g 15 -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$4"; }
mkdir -p ../optionschool-shrink-the-loss-9x16/plates
case "$1" in
  1a) enc r1 0 1082 plates/plate_a.mp4 ;;
  1b) enc r1 1276 212 plates/plate_b.mp4 ;;
  2) enc r2 0 1650 ../optionschool-shrink-the-loss-9x16/plates/plate_a.mp4 ;;
esac
