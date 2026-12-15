#!/usr/bin/env bash
# B-roll for the "childhood wounds" reel (no clip from an earlier reel: tools/broll_ledger.py check): Pexels clips (cache/pexels, plan/broll_picks.json) cut to their slots.
# top = the split's top window 1080x860; full = 9:16 1080x1920. Each file starts at its in-point (media start 0).
cd "$(dirname "$0")/.." || exit 1
P=cache/pexels; O=assets/video; mkdir -p $O
G="eq=contrast=1.04:saturation=1.06"
enc() { ffmpeg -nostdin -v error -y -ss "$2" -t "$3" -i "$P/$1.mp4" -an -vf "$4,$G,unsharp=5:5:0.3,format=yuv420p" -r 30 -g 30 -c:v libx264 -crf 14 "$O/$5.mp4"; }
top() { w=$(ffprobe -v error -select_streams v -show_entries stream=width -of csv=p=0 $P/$1.mp4); h=$(ffprobe -v error -select_streams v -show_entries stream=height -of csv=p=0 $P/$1.mp4)
  cw=$(python3 -c "print(round($h*1080/860/2)*2)"); x=$(python3 -c "print(max(0,min($w-$cw,round($w*$5-$cw/2))))")
  enc $1 $2 $3 "crop=$cw:$h:$x:0,scale=1080:860:flags=lanczos" $4; }
full() { w=$(ffprobe -v error -select_streams v -show_entries stream=width -of csv=p=0 $P/$1.mp4); h=$(ffprobe -v error -select_streams v -show_entries stream=height -of csv=p=0 $P/$1.mp4)
  cw=$(python3 -c "print(min($w, round($h*9/16/2)*2))"); x=$(python3 -c "print(max(0,min($w-$cw,round($w*$5-$cw/2))))")
  enc $1 $2 $3 "crop=$cw:$h:$x:0,scale=1080:1920:flags=lanczos" $4; }
enc 9574720 0.5 13.0 "crop=1206:960:300:0,scale=1080:860:flags=lanczos" t_hook   # the whole split: a small South Asian boy, hurt, stares into the lens (crop keeps his wrist thread and the paper out)
full 17996190 12.0 3.0 f_boy 0.38      # a parent's disappointment: the same boy, full screen (the child on the receiving end)
full 7492891 0.8 2.0 f_tiger 0.47      # a tiger (roar)
full 35219401 3.0 3.0 f_blood 0.5      # floods you with cortisol (3D render: red blood cells rushing through a vessel)
full 8693323 4.0 4.5 f_cry 0.42        # you're not good enough (Indian man rubbing his eyes, distressed)
full 35332817 2.5 2.5 f_years 0.5      # On repeat for years (day-per-page diary riffling fast)
full 29184317 4.5 4.0 f_trained 0.4    # doing what it was trained to do (signals firing along the same neural paths)
full 35003022 2.0 3.0 f_retrain 0.5    # what's trained can be retrained (neurons and their connections)
# the brain: one clean frame of 18388881 (line-drawn head, neon brain) with its yellow scribbles and blue dot keyed out
# (cache/brain_clean.png, build/brain_clean.py), held as a still; the region highlights are drawn in index.html
python3 build/brain_clean.py
ffmpeg -nostdin -v error -y -loop 1 -t 9 -i cache/brain_clean.png -vf "crop=810:1440:597:0,scale=1080:1920:flags=lanczos,format=yuv420p" \
  -r 30 -g 30 -c:v libx264 -crf 14 -tune stillimage $O/f_brain.mp4
echo BROLL DONE
