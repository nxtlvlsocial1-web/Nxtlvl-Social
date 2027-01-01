#!/bin/bash
# the longer film: new frames, the rest from the first cut, music and sounds, checks
cd "$(dirname "$0")"; D=/dev/shm/ir; L=$D/chain52.log; V=$PWD/../send/wide/nxtlvl_intro_youtube_16x9_v1.mp4; K=$(ls -d /root/.claude/plugins/synced/*/real-sfx/skills/real-sfx | head -1); echo start > $L; mkdir -p $D/mix
g() { node shoot.mjs $D/$1 $2 $3 $4 | grep -v GPU >> $D/n52.log; }
(g nb 144 420 6; g nd 1480 1581 8) & (g nb 420 681 6; g nd 1224 1262 8) & (g nd 1262 1480 8) & wait; echo "frames $(ls $D/nb | wc -l) $(ls $D/nd | wc -l)" >> $L
[ "$(ls $D/nb | wc -l)" = 537 ] && [ "$(ls $D/nd | wc -l)" = 357 ] || { echo "STOP: frames missing" >> $L; echo done > $D/chain52.done; exit 1; }
J="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,settb=1/60,setpts=N"; T="format=yuv420p,setsar=1,settb=1/60,setpts=N"
ffmpeg -v error -y -i $V -framerate 60 -start_number 144 -i $D/nb/%04d.jpg -i $V -framerate 60 -start_number 1224 -i $D/nd/%04d.jpg -i $V -filter_complex "[0:v]trim=start_frame=0:end_frame=144,$T[a];[1:v]$J[b];[2:v]trim=start_frame=441:end_frame=984,$T[c];[3:v]$J[d];[4:v]trim=start_frame=1101:end_frame=2640,$T[e];[a][b][c][d][e]concat=n=5:v=1[v]" -map "[v]" -r 60 -c:v libx264 -preset medium -crf 15 -maxrate 15M -bufsize 28M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart $D/picture52.mp4 >> $L 2>&1 || echo "STOP: picture failed" >> $L
python3 -I cues52.py $D/picture52.mp4 "$PWD/sound/music52.wav" $D/cues52.json >> $L; python3 $K/scripts/mix.py $D/cues52.json --out $D/mix/v52.mp4 --duck --target-lufs -14 | tail -9 >> $L; echo done > $D/chain52.done
