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
top 17996190 1.0 13.5 t_boy 0.38       # the whole split: One sentence from a parent ... more like him? (South Asian boy looking down)
full 18333010 3.0 4.0 f_brain 0.5      # your brain's threat system, the amygdala (glowing neural fibres)
full 7492891 0.8 2.0 f_tiger 0.47      # a tiger (roar)
full 8555702 1.0 3.5 f_cortisol 0.5    # floods you with cortisol (man on a sofa gripping his head, face hidden)
full 8693323 4.0 4.5 f_cry 0.42        # you're not good enough (Indian man rubbing his eyes, distressed)
full 8477559 0.3 3.0 f_years 0.5      # On repeat for years (young Indian man, head bowed)
full 5835697 1.5 6.5 f_calm 0.45       # you were never broken (a hand opens a sunlit window; stop by 8.0 s, hair enters after)
full 7714899 3.0 3.5 f_retrain 0.5     # what's trained can be retrained (hands planting a seedling)
echo BROLL DONE
