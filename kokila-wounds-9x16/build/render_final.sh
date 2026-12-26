#!/usr/bin/env bash
# Dr Kokila "childhood wounds" reel, 9:16 final (delivery quality). Picture at 11 Mb/s with --sdr (her last reel's settings: under
# 100 MB with no second encode), then her cleaned voice, then the sound effects (build/sfx_sheet.py + real-sfx mix.py,
# voice-safe, -14 LUFS); the video stream is copied, never re-encoded. Stops if the picture render fails.
# Run detached: setsid nohup bash build/render_final.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1
mkdir -p renders
V=${V:-1}
NAME=${NAME:-kokila-wounds}  # LAYOUT=framed NAME=kokila-wounds-framed: the framed version
OUT=renders/nxtlvl_${NAME}_reels_9x16_v$V.mp4
LOG=renders/final.log
: > $LOG
python3 build/generate.py >> $LOG 2>&1 || { echo "GEN FAILED" >> $LOG; exit 1; }
DUR=$(python3 -c "import re;print(re.search(r'data-duration=\"([0-9.]+)\" data-fps',open('index.html').read()).group(1))")
rm -f renders/final_master.mp4 "$OUT"
npx --yes hyperframes@0.8.203 render -c index.html --quality high --video-bitrate 9M --sdr -w 3 -o renders/final_master.mp4 >> $LOG 2>&1
RC=$?; echo "RENDER EXIT $RC" >> $LOG
if [ $RC -ne 0 ] || [ ! -s renders/final_master.mp4 ]; then echo "MIX skipped (render failed)" >> $LOG; exit 1; fi
ffmpeg -v error -y -i assets/audio/voice.wav -af "highpass=f=80,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,apad=whole_dur=$DUR,atrim=0:$DUR" assets/audio/voice_clean.wav >> $LOG 2>&1
ffmpeg -v error -y -i renders/final_master.mp4 -i assets/audio/voice_clean.wav -map 0:v -map 1:a -c:v copy -c:a pcm_s16le renders/final_voice.mov >> $LOG 2>&1
echo "VOICE EXIT $?" >> $LOG
SFX_SKILL=$(dirname "$(dirname "$(ls -d /root/.claude/skills/synced/*/real-sfx/scripts/mix.py /root/.claude/plugins/synced/*/real-sfx/skills/real-sfx/scripts/mix.py /root/.claude/skills/real-sfx/scripts/mix.py 2>/dev/null | head -1)")")
[ -f "$SFX_SKILL/scripts/mix.py" ] || { echo "MIX skipped (real-sfx skill not found)" >> $LOG; exit 1; }
rm -f renders/final_sfx.mp4
python3 build/sfx_sheet.py "$PWD/renders/final_voice.mov" --out "$PWD/renders/cues_final.json" >> $LOG 2>&1
(cd "$SFX_SKILL" && python3 scripts/mix.py "$OLDPWD/renders/cues_final.json" --out "$OLDPWD/renders/final_sfx.mp4" --voice-safe --target-lufs -14) >> $LOG 2>&1
RC=$?; echo "SFX EXIT $RC" >> $LOG
[ $RC -eq 0 ] || { echo "MIX skipped (sfx mix failed)" >> $LOG; exit 1; }
ffmpeg -v error -y -i renders/final_sfx.mp4 -map 0:v -map 0:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT" >> $LOG 2>&1
echo "ENC EXIT $?" >> $LOG
echo "ALL DONE" >> $LOG
