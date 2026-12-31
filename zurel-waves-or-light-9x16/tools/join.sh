#!/usr/bin/env bash
# join.sh OUT.mp4: build/parts/*.mp4 in order plus the sound -> OUT_MASTER.mp4 (top quality, for Drive) and OUT.mp4 (upload copy, under 100 MB)
for f in build/parts/[0-9]*.mp4; do echo "file '$PWD/$f'"; done > build/parts/list.txt; M="${1%.mp4}_MASTER.mp4"; mkdir -p "$(dirname "$1")"
ffmpeg -v error -y -f concat -safe 0 -i build/parts/list.txt -i assets/audio/mix.flac -map 0:v -map 1:a -t 57 -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$M" && ffmpeg -v error -stats -y -i "$M" -c:v libx264 -preset slow -crf 17 -profile:v high -maxrate 13.2M -bufsize 26M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$1"
