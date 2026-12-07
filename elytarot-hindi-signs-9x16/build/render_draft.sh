#!/usr/bin/env bash
# Ely Tarot Hindi "संकेत" reel (87 s, footage + 3D cards) draft render, for approval. Audio is assets/audio/mix.wav (build/mix_audio.py).
# Run detached, on its own line:  setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1
mkdir -p renders
OUT=renders/preview_elytarot_hindi-sanket_9x16_v1.mp4
npx --yes hyperframes@0.9.93 render --quality draft -w 3 -o "$OUT" > renders/draft.log 2>&1
RC=$?
echo "EXIT $RC" >> renders/draft.log
[ $RC -eq 0 ] || exit $RC
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "$OUT" >> renders/draft.log 2>&1
