#!/usr/bin/env bash
# B-roll for the "childhood wounds" reel: Pexels clips (cache/pexels, plan/broll_picks.json) cut to their slots.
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
top 10515013 0.5 5.8 t_parent 0.5      # One sentence from a parent can lower a child's IQ (Indian man, disappointed head shake)
top 17996190 1.0 9.0 t_boy 0.38        # One sentence ... Why can't you be more like him? (South Asian boy looking down)
full 18333010 3.0 4.0 f_brain 0.5      # your brain's threat system, the amygdala (glowing neural fibres)
full 7492891 0.8 2.0 f_tiger 0.47      # a tiger (roar)
full 16072503 4.5 3.0 f_disappoint 0.47   # a parent's disappointment (Indian man, stern look)
full 6269163 8.6 3.0 f_cortisol 0.5    # floods you with cortisol (South Asian man, hands over face)
full 8693323 4.0 4.5 f_cry 0.42        # you're not good enough (Indian man rubbing his eyes, distressed)
full 18146766 15.4 3.0 f_years 0.5     # On repeat for years (Indian woman looking down)
full 8045183 3.4 6.5 f_calm 0.5        # you were never broken (silhouette opens the curtains to sunlight)
full 7714899 3.0 3.5 f_retrain 0.5     # what's trained can be retrained (hands planting a seedling)
echo BROLL DONE
