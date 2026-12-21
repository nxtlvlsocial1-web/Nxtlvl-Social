#!/bin/bash
# qa.sh <key>: 16 frames across the episode into out/<key>/qa/sheet.png, plus loudness
cd /home/user/Nxtlvl-Social/afterdark-longform/out/$1 || exit 1
V=afterdark_$1_youtube_16x9.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $V)
mkdir -p qa; rm -f qa/f*.png
for i in $(seq 0 15); do t=$(python3 -c "print(round(($i+.5)*$D/16,2))"); ffmpeg -v error -y -ss $t -i $V -frames:v 1 -vf scale=480:-2 qa/f$(printf %02d $i).png; done
python3 -c "
from PIL import Image
import glob
fs=sorted(glob.glob('qa/f*.png')); ims=[Image.open(f) for f in fs]
W=Image.new('RGB',(480*4,270*4))
for i,im in enumerate(ims): W.paste(im,((i%4)*480,(i//4)*270))
W.save('qa/sheet.png')"
ffmpeg -hide_banner -i $V -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
