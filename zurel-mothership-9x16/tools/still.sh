#!/usr/bin/env bash
# still.sh FRAME.png OUT.jpg NUMBER: one frame with the final look and its captions.
ffmpeg -v error -y -loop 1 -framerate 30 -i "$1" -filter_complex "$(cat tools/look.txt | sed 's/^\[0:v\]/[0:v]scale=1080:1920,/'),setpts=PTS+$3/30/TB,ass=captions.ass:fontsdir=assets/fonts,format=yuvj444p[v]" -map "[v]" -frames:v 1 -q:v 2 "$2"
