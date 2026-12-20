#!/usr/bin/env bash
# The whole 30 s delivery chain, unattended, on the laptop (Git Bash). Launch detached from PowerShell:
#   Start-Process "C:\Program Files\Git\bin\bash.exe" -ArgumentList '-lc','"/c/Users/risha/Videos/Desktop/Claude Renders/repo/ai-nxtlvl-studio-9x16/build/final30.sh"' -WindowStyle Hidden
# Steps: wait for the movement re-render -> cut every clip -> clip QC -> HyperFrames render (40 fps, delivery)
# -> film grain + AAC -> video QC on the final and every clip -> loudness -> contact sheet. Log: renders/final30.log
cd "$(dirname "$0")/.." || exit 1
STUDIO="C:/Users/risha/Videos/Desktop/Claude Renders/studio"
OUTNAME="ainxtlvl_studio_reels_9x16_v2.mp4"
export HYPERFRAMES_NO_TELEMETRY=1 PYTHONIOENCODING=utf-8
mkdir -p renders
LOG=renders/final30.log
: > "$LOG"
say() { echo "$(date +%H:%M:%S)  $*" >> "$LOG"; }

say "waiting for the movement re-render"
until grep -q "fix done" "$STUDIO/c30v/queue.log" 2>/dev/null; do sleep 30; done
say "movement re-render finished: $(grep 'end mov_directed fix' "$STUDIO/c30v/queue.log" | tail -1)"

say "cutting clips"
python build/prep_clips30.py "$STUDIO" >> "$LOG" 2>&1 || { say "FAILED: clip cutting"; exit 1; }
grep -q "nothing held" "$LOG" || { say "FAILED: a clip would hold frames (see above)"; exit 1; }

say "rendering the edit (HyperFrames, delivery quality)"
rm -f renders/master30.mp4
npx --yes hyperframes@0.8.203 render -w 4 --quality delivery -o renders/master30.mp4 >> "$LOG" 2>&1
RC=$?
say "render exit $RC"
[ $RC -eq 0 ] && [ -s renders/master30.mp4 ] || { say "FAILED: render"; exit 1; }

say "grain pass"
ffmpeg -v error -y -i renders/master30.mp4 -vf "noise=alls=10:allf=t" -c:v libx264 -crf 17 -preset slow \
  -pix_fmt yuv420p -r 40 -c:a aac -b:a 192k -movflags +faststart "renders/$OUTNAME" >> "$LOG" 2>&1 \
  || { say "FAILED: grain pass"; exit 1; }

say "video QC (final + every clip)"
python build/qc_video30.py "renders/$OUTNAME" > renders/qc30.txt 2>&1
say "video QC exit $? : $(tail -1 renders/qc30.txt)"

say "loudness"
ffmpeg -hide_banner -nostats -i "renders/$OUTNAME" -af ebur128=peak=true -f null - 2>&1 | tail -14 > renders/loudness30.txt
say "loudness: $(grep -E '^\s+I:' renders/loudness30.txt | head -1 | tr -s ' ') / $(grep -E 'Peak:' renders/loudness30.txt | tail -1 | tr -s ' ')"

ffmpeg -v error -y -i "renders/$OUTNAME" -vf "fps=1,scale=216:384,tile=10x3" -frames:v 1 renders/sheet30.png
say "DONE renders/$OUTNAME"
