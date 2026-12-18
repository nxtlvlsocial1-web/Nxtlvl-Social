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
# v8 (owner: "these clips don't feel positive and very aesthetically good"): every clip warm, soft light, no distress
# the whole split: an Indian boy by a sheer curtain in soft window light, looking up, pensive (top of the vertical frame,
# his tablet stays below the crop), played at 0.77x to fill the 13 s
ffmpeg -nostdin -v error -y -i $P/9347899.mp4 -t 10 -an -vf "crop=2160:1720:0:0,scale=1080:860:flags=lanczos,setpts=PTS*1.3,$G,unsharp=5:5:0.3,format=yuv420p" -r 30 -g 30 -c:v libx264 -crf 14 $O/t_hook.mp4
# a parent's disappointment: the same boy full screen, eyes closing in a quiet sigh (tablet cropped out below)
ffmpeg -nostdin -v error -y -ss 3.2 -t 3.0 -i $P/9347899.mp4 -an -vf "crop=1404:2496:220:0,scale=1080:1920:flags=lanczos,$G,unsharp=5:5:0.3,format=yuv420p" -r 30 -g 30 -c:v libx264 -crf 14 $O/f_boy.mp4
full 39692150 0.3 3.0 f_broken 0.5      # you were never broken: a silhouette reaching for the sun over the sea at golden hour
full 33489859 0.5 4.5 f_hug 0.5         # it wasn't their fault: mother and daughter holding each other under a tree at golden hour (backs to camera)
full 35437372 4.5 2.0 f_tiger 0.5       # a wild Bengal tiger walking down a red-earth forest track, soft green bokeh
full 7794281 1.9 3.0 f_flood 0.5        # floods you with cortisol: golden-amber ink billowing through water
full 3130376 5.0 4.0 f_rain 0.55        # you're not good enough: rain on glass before a golden sunset, warm bokeh
# on repeat for years: a pastel teal-and-peach sky, clouds drifting (played 2x so the time passing shows)
ffmpeg -nostdin -v error -y -ss 2.0 -t 5.0 -i $P/6772135.mp4 -an -vf "setpts=PTS/2,crop=ih*9/16:ih,scale=1080:1920:flags=lanczos,$G,format=yuv420p" -r 30 -g 30 -c:v libx264 -crf 14 $O/f_years.mp4
# trained pathway: one winding road through green hills (1.1x, biased up, keeps the corner hut out)
ffmpeg -nostdin -v error -y -ss 4.0 -t 4.0 -i $P/38237960.mp4 -an -vf "scale=1188:2112:flags=lanczos,crop=1080:1920:54:40,$G,unsharp=5:5:0.3,format=yuv420p" -r 30 -g 30 -c:v libx264 -crf 14 $O/f_road.mp4
full 15499822 6.5 3.5 f_sunrise 0.5     # what's trained can be retrained: sun rising over misty fields
# the brain: one clean frame of 18388881 (line-drawn head, neon brain) with its yellow scribbles and blue dot keyed out
# (build/brain_clean.py), recoloured light and warm (build/brain_light.py); region highlights are drawn in index.html
python3 build/brain_clean.py && python3 build/brain_light.py
ffmpeg -nostdin -v error -y -loop 1 -t 9 -i cache/brain_light.png -vf "crop=810:1440:597:0,scale=1080:1920:flags=lanczos,format=yuv420p" \
  -r 30 -g 30 -c:v libx264 -crf 14 -tune stillimage $O/f_brain.mp4
echo BROLL DONE
