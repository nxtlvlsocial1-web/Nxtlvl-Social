#!/bin/bash
# joins the new frames (0-944, 3350-3599) with the second cut (its frames 465-2869), adds the sound, writes v60c.mp4
cd "$(dirname "$0")"; D=/dev/shm/ir; F=$D/f5; L=$D/join60c.log; V=$PWD/../send/wide/nxtlvl_intro_youtube_16x9_v2.mp4; K=$(ls -d /root/.claude/plugins/synced/*/real-sfx/skills/real-sfx | head -1); mkdir -p $D/mix; echo start > $L; while [ ! -e $D/draw60b.done ]; do sleep 1; done
[ "$(ls $F | wc -l)" = 1195 ] || { echo "STOP: frames $(ls $F | wc -l)" >> $L; echo done > $D/join60c.done; exit 1; }
J="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,settb=1/60,setpts=N"; T="format=yuv420p,setsar=1,settb=1/60,setpts=N"
# the line "Example brand and numbers" stays as long as the finding card with its numbers does (frames 1290-1341 of the film)
ffmpeg -v error -y -ss 13.45 -i $V -frames:v 1 -vf "crop=500:72:100:960" $D/label.png
Y="scale=out_color_matrix=bt709:out_range=tv,format=yuva420p,settb=1/60,setpts=N,fade=t=out:st=0.5:d=0.35:alpha=1,trim=end_frame=52,setpts=PTS+345"
(ffmpeg -v error -y -framerate 60 -start_number 0 -i $F/%04d.jpg -i $V -framerate 60 -start_number 3350 -i $F/%04d.jpg -loop 1 -framerate 60 -t 1 -i $D/label.png -filter_complex "[0:v]trim=end_frame=945,$J[a];[1:v]trim=start_frame=465:end_frame=2870,$T[b0];[3:v]$Y[lab];[b0][lab]overlay=100:960:eof_action=pass,$T[b];[2:v]$J[c];[a][b][c]concat=n=3:v=1[v]" -map "[v]" -r 60 -c:v libx264 -preset medium -crf 15 -maxrate 13.2M -bufsize 26M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart $D/picture60c.mp4 >> $L 2>&1 || echo "STOP: picture" >> $L) &
(ffmpeg -v error -y -f lavfi -i color=black:s=320x180:r=60:d=60 -c:v libx264 -preset ultrafast $D/blank60.mp4; python3 -I cues60.py $D/blank60.mp4 "$PWD/sound/music60.wav" $D/cues60.json >> $L; python3 $K/scripts/mix.py $D/cues60.json --out $D/mix/s60c.mp4 --duck --target-lufs -14 | grep loudness >> $L) & wait
ffmpeg -v error -y -i $D/picture60c.mp4 -i $D/mix/s60c.mp4 -map 0:v -map 1:a -c copy -movflags +faststart $D/mix/v60c.mp4 >> $L 2>&1; echo done > $D/join60c.done
