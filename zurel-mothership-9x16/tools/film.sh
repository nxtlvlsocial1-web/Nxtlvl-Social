#!/usr/bin/env bash
# film.sh OUT.mp4 [FRAMES]: the finished reel from frames/: lights' halo, grade, grain, captions, sound. Run from the project folder.
n=${2:-1614}
ffmpeg -v error -stats -y -framerate 30 -start_number 0 -i frames/%04d.png -i assets/audio/mix.flac -frames:v "$n" -filter_complex "$(cat tools/look.txt),ass=captions.ass:fontsdir=assets/fonts,format=yuv420p[v]" -map "[v]" -map 1:a -t "$(awk "BEGIN{print $n/30}")" -c:v libx264 -preset slow -crf 17 -profile:v high -maxrate 13.5M -bufsize 26M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$1"
