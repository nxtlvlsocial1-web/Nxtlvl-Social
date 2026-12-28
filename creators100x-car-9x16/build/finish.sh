#!/bin/bash
# finish.sh <frames dir> <out.mp4> <width> <height> <crf>: picture + clip cards + captions + mix, then the checks. Run from the project folder.
# plan/cards.mkv (frames 200-333) and plan/overlay.mkv: colour on top, transparency below (overlay_pack.sh)
set -e; F=${1:-frames}; O=${2:-renders/nxtlvl_car_reels_9x16_v5.mp4}; W=${3:-1080}; H=${4:-1920}; Q=${5:-14}; NF=605; mkdir -p renders
PY=python3; $PY -c "" 2>/dev/null || PY=python; $PY build/match.py "$F"
rm -rf "${F:?}/j"; mkdir -p "$F/j"; cp -l "$F"/f_????.png "$F/j/"; cp -f --remove-destination "$F"/m/f_????.png "$F/j/"     # j = all frames, with the matched ones swapped in
$PY build/timeline.py "$F"                                                                                                 # v3 = the edit, 605 frames
KEY="split[p][q];[p]crop=1080:1920:0:0,format=rgba[c];[q]crop=1080:1920:0:1920,format=gray[d];[c][d]alphamerge,scale=$W:$H:flags=lanczos"
ffmpeg -y -v error -framerate 30 -i "$F/v3/f_%04d.png" -i plan/cards.mkv -i plan/overlay.mkv -i assets/final_mix.m4a -filter_complex "[0:v]scale=$W:$H:flags=lanczos,format=rgba[a];[1:v]setpts=PTS+199/30/TB,${KEY}[k];[2:v]split[p2][q2];[p2]crop=1080:1920:0:0,format=rgba[c2];[q2]crop=1080:1920:0:1920,format=gray[d2];[c2][d2]alphamerge,scale=$W:$H:flags=lanczos[t0];[a][k]overlay=format=auto:eof_action=pass[ak];[ak][t0]overlay=format=auto,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" -map "[v]" -map 3:a -frames:v $NF -c:v libx264 -preset slow -crf $Q -maxrate 24M -bufsize 48M -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a copy -movflags +faststart "$O"
N=$(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$O" | tr -dc 0-9); [ "$N" = $NF ] || { echo "WRONG FRAME COUNT: $N"; exit 1; }
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -show_entries format=duration,size -of default=nw=1 "$O"
ffmpeg -hide_banner -i "$O" -vf blackdetect=d=0.03:pix_th=0.05,freezedetect=n=0.0003:d=0.4 -af ebur128=peak=true -f null - 2>&1 | grep -E "black_start|freeze_start|I:|Peak:" | tail -8
