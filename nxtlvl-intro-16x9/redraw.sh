#!/bin/bash
# the corrected words (only Claude "works", the others come soon) and the finished robot words; then the film is joined again
cd "$(dirname "$0")"; D=/dev/shm/ir; L=$D/again53.log; V=$PWD/../send/wide/nxtlvl_intro_youtube_16x9_v1.mp4; echo start > $L
g() { node shoot.mjs $D/$1 $2 $3 $4 | grep -v GPU >> $L; }
(g nb4 144 400 6) & (g nd4 1376 1428 8) & (g nd4 1428 1480 8) & wait
mkdir -p $D/nb5 $D/nd5; cp -l --update=none $D/nb4/*.jpg $D/nb5/; cp -l --update=none $D/nb/*.jpg $D/nb5/; cp -l --update=none $D/nd4/*.jpg $D/nd5/; cp -l --update=none $D/nd3/*.jpg $D/nd5/; echo "frames $(ls $D/nb4 | wc -l) $(ls $D/nb5 | wc -l) $(ls $D/nd4 | wc -l) $(ls $D/nd5 | wc -l)" >> $L
J="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,settb=1/60,setpts=N"; T="format=yuv420p,setsar=1,settb=1/60,setpts=N"
ffmpeg -v error -y -i $V -framerate 60 -start_number 144 -i $D/nb5/%04d.jpg -i $V -framerate 60 -start_number 1224 -i $D/nd5/%04d.jpg -i $V -filter_complex "[0:v]trim=start_frame=0:end_frame=144,$T[a];[1:v]$J[b];[2:v]trim=start_frame=441:end_frame=984,$T[c];[3:v]$J[d];[4:v]trim=start_frame=1101:end_frame=2640,$T[e];[a][b][c][d][e]concat=n=5:v=1[v]" -map "[v]" -r 60 -c:v libx264 -preset medium -crf 15 -maxrate 15M -bufsize 28M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart $D/picture52c.mp4 >> $L 2>&1 || echo "STOP: picture failed" >> $L
ffmpeg -v error -y -i $D/picture52c.mp4 -i $D/mix/v52b.mp4 -map 0:v -map 1:a -c copy -movflags +faststart $D/mix/final53.mp4 >> $L 2>&1; echo done > $D/again53.done
