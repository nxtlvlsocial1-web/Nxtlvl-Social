#!/bin/bash
# assemble.sh FILM FRAMES_DIR FPS OUT.mp4 [WIDTHxHEIGHT]: frames plus the names and the logo, looping cleanly. FILM: liquid-gold, in-bloom, tide or celestial
set -e; D=$(cd "$(dirname "$0")" && pwd); O=$D/assets/overlays; SZ=${5:-1080x1920}; W=${SZ%x*}; H=${SZ#*x}
f() { echo "[$1:v]scale=$W:$H,format=rgba,fade=in:st=$2:d=$4:alpha=1,fade=out:st=$3:d=$5:alpha=1[o$1]"; }
case $1 in
  liquid-gold) A=muse; B=duo; L=logo; T="$(f 1 2.7 3.85 0.5 0.3);$(f 2 5.45 6.3 0.35 0.28);$(f 3 7.65 8.68 0.4 0.26)";;
  in-bloom) A=fleur; B=papillon; L=logo_wine; T="$(f 1 2.1 3.38 0.5 0.3);$(f 2 5.5 6.3 0.35 0.28);$(f 3 7.65 8.68 0.4 0.26)";;
  tide) A=conch; B=ocean; L=logo; T="$(f 1 1.9 3.28 0.5 0.3);$(f 2 5.6 6.3 0.35 0.28);$(f 3 7.65 8.68 0.4 0.26)";;
  celestial) A=soleil; B=astra; L=logo; T="$(f 1 2.0 3.28 0.5 0.3);$(f 2 5.4 6.3 0.35 0.28);$(f 3 7.65 8.68 0.4 0.26)";;
esac
if [ -f "$2/0001.png" ]; then IN=(-i "$2/%04d.png"); else IN=(-pattern_type glob -i "$2/*.png"); fi
BASE="[0:v]scale=$W:$H:flags=lanczos,fps=30,noise=alls=3:allf=t[b]"; CL=()
if [ -f "$O/${A}_clear.png" ]; then  # fade the stars out just behind the lettering, in time with it
  for m in $A $B $L; do CL+=(-loop 1 -framerate 30 -t 9 -i "$O/${m}_clear.png"); done
  er=$(printf 'erosion,%.0s' {1..10}); di=$(printf 'dilation,%.0s' {1..10})
  c() { echo "[$1:v]scale=$W:$H,format=gray[m$1];[s$1][m$1]alphamerge,$(echo "$T" | tr ';' '\n' | sed -n "$2p" | grep -o 'fade=in.*alpha=1')[c$1]"; }
  BASE="[0:v]scale=$W:$H:flags=lanczos,fps=30,format=gbrp,split=2[a][e];[e]${er}${di}gblur=sigma=6,format=rgba,split=3[s5][s6][s7];$(c 5 1);$(c 6 2);$(c 7 3);[a][c5]overlay=shortest=1:format=gbrp[p];[p][c6]overlay=shortest=1:format=gbrp[q];[q][c7]overlay=shortest=1:format=gbrp,noise=alls=3:allf=t[b]"
fi
ffmpeg -v error -y -framerate "$3" "${IN[@]}" -loop 1 -framerate 30 -t 9 -i "$O/$A.png" -loop 1 -framerate 30 -t 9 -i "$O/$B.png" -loop 1 -framerate 30 -t 9 -i "$O/$L.png" -f lavfi -t 9 -i anullsrc=r=48000:cl=stereo "${CL[@]}" -filter_complex \
"$BASE;$T;[b][o1]overlay=shortest=1[x];[x][o2]overlay=shortest=1[y];[y][o3]overlay=shortest=1,format=yuv420p[v]" \
-map "[v]" -map 4:a -t 9 -r 30 -c:v libx264 -crf 18 -preset slow -c:a aac -b:a 128k -movflags +faststart "$4"
