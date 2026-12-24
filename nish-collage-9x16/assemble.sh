#!/bin/bash
# ./assemble.sh FRAMES_DIR AUDIO.wav OUT.mp4   270 frames, 30 fps, 9 s
set -e
ffmpeg -v error -y -framerate 30 -i "$1/%04d.png" -i "$2" -t 9 -c:v libx264 -preset slow -crf 15 -maxrate 20M -bufsize 30M -profile:v high -pix_fmt yuv420p \
  -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$3"
