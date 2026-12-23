#!/usr/bin/env bash
# Rebuild her base assets from footage/raw.mov (the Drive take; not in git):
# words_raw -> tight cut -> words_check -> words_final, then face_full / face_split / voice.wav / last_full.png.
# Needs faster-whisper (pip install faster-whisper). Run detached: setsid nohup bash build/base.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
LOG=cache/base.log; mkdir -p cache plan assets/video assets/audio assets/img; : > $LOG
run() { "$@" >> $LOG 2>&1 || { echo "FAILED: $*" >> $LOG; exit 1; }; }
run ffmpeg -v error -y -i footage/raw.mov -vn -ac 1 -ar 16000 -c:a pcm_s16le cache/raw16.wav
[ -s plan/words_raw.json ] || run python3 build/transcribe.py cache/raw16.wav plan/words_raw.json
run python3 build/tight.py
run ffmpeg -v error -y -i assets/video/tight.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le cache/tight16.wav
run python3 build/transcribe.py cache/tight16.wav plan/words_check.json
run python3 build/words_final.py
run ffmpeg -v error -y -i assets/video/tight.mp4 -an -c:v copy assets/video/face_full.mp4
run ffmpeg -v error -y -i assets/video/tight.mp4 -an -vf "crop=1080:1060:0:300" -c:v libx264 -crf 12 -preset medium -pix_fmt yuv420p assets/video/face_split.mp4
run ffmpeg -v error -y -i assets/video/tight.mp4 -vn -ac 2 -ar 48000 -c:a pcm_s16le assets/audio/voice.wav
run ffmpeg -v error -y -sseof -0.05 -i assets/video/tight.mp4 -frames:v 1 -update 1 assets/img/last_full.png
echo "BASE DONE" >> $LOG
