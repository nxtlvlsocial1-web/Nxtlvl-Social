#!/bin/bash
# frames/ + captions + mix -> renders/<name>.mp4, then the checks. Run from the project folder.
set -e; mkdir -p renders; N=${1:-nxtlvl_departures_reels_9x16_v1}
ffmpeg -y -v error -stats -framerate 30 -i frames/f_%04d.png -i assets/final_mix.m4a -vf "ass=plan/captions.ass:fontsdir=assets/fonts,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -frames:v 930 -c:v libx264 -preset slow -crf 14 -maxrate 24M -bufsize 48M -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a copy -movflags +faststart -shortest renders/$N.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -show_entries format=duration,size -of default=nw=1 renders/$N.mp4
ffmpeg -hide_banner -i renders/$N.mp4 -vf blackdetect=d=0.03:pix_th=0.05,freezedetect=n=0.0003:d=0.4 -af ebur128=peak=true -f null - 2>&1 | grep -E "black_start|freeze_start|I:|Peak:" | tail -8
