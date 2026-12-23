#!/usr/bin/env bash
# B-roll for the "panic attack 5-4-3-2-1" reel: Pexels clips (cache/pexels, none used in an earlier reel:
# tools/broll_ledger.py check) cut to their slots. Owner: every clip warm, soft light, positive.
# top = the split's top window 1080x860; full = 9:16 1080x1920. Each file starts at its in-point (media start 0).
# full ID IN LEN OUT X [SPEED]: LEN is the output length; SPEED < 1 plays it slower (setpts), X the crop centre (0-1).
cd "$(dirname "$0")/.." || exit 1
P=cache/pexels; O=assets/video; mkdir -p $O
G="eq=contrast=1.04:saturation=1.06"
dim() { ffprobe -v error -select_streams v -show_entries stream=$2 -of csv=p=0 $P/$1.mp4; }
enc() { ffmpeg -nostdin -v error -y -ss "$2" -t "$(python3 -c "print(round($3*${6:-1},3))")" -i "$P/$1.mp4" -an \
  -vf "setpts=(PTS-STARTPTS)/${6:-1},$4,$G,unsharp=5:5:0.3,format=yuv420p" -r 30 -g 30 -c:v libx264 -crf 14 "$O/$5.mp4"; }
full() { w=$(dim $1 width); h=$(dim $1 height)
  if [ "$1" = 9346244 ]; then enc $1 $2 $3 "crop=1800:3200:0:300,scale=1080:1920:flags=lanczos" $4 ${6:-1}; return; fi
  cw=$(python3 -c "print(min($w, round($h*9/16/2)*2))"); x=$(python3 -c "print(max(0,min($w-$cw,round($w*$5-$cw/2))))")
  enc $1 $2 $3 "crop=$cw:$h:$x:0,scale=1080:1920:flags=lanczos" $4 ${6:-1}; }
# the split's top (10.4 s): warm coral ink swirling (the panic), the woman by the window, hand to her forehead,
# worried (9346244, cropped left of x 1800 so the tea-bag tag's logo stays out), then eyes closed, breathing, calm (4334057)
ffmpeg -nostdin -v error -y -ss 8.0 -t 2.3 -i $P/7565459.mp4 -ss 7.3 -t 2.7 -i $P/9346244.mp4 -ss 0 -t 5.56 -i $P/4334057.mp4 -an -filter_complex \
  "[0:v]setpts=PTS-STARTPTS,fps=30,crop=1356:1080:346:0,scale=1080:860:flags=lanczos[a];\
[1:v]setpts=PTS-STARTPTS,fps=30,crop=1800:1433:0:330,scale=1080:860:flags=lanczos[b];\
[2:v]setpts=PTS-STARTPTS,fps=30,crop=2712:2160:1128:0,scale=1080:860:flags=lanczos[c];\
[a][b][c]concat=n=3:v=1,$G,unsharp=5:5:0.4,format=yuv420p[v]" -map "[v]" -r 30 -g 30 -c:v libx264 -crf 14 $O/t_hook.mp4
full 9346244 0.0 3.7 f_future 0.5 0.55   # nervous about the future: she gazes out of the window, played slower
full 9346244 4.0 3.2 f_present 0.5      # back to the present moment: a sip of tea, a soft smile
full 37426480 0.0 2.2 f_see 0.5         # five things you can see: a woman looks up at red gulmohar blossom in the sun
full 8357462 2.5 2.6 f_touch 0.45       # four things you can touch: a hand gliding through soft wheat ears
full 30265681 0.5 1.9 f_hear 0.5        # three things you can hear: a warbler singing on a branch
full 9346244 2.0 2.0 f_smell 0.5        # two things you can smell: she breathes in her tea, eyes down, smiling
full 7281326 4.0 1.95 f_taste 0.5       # one thing you can taste: honey dripping from a dipper
full 30305461 3.5 3.8 f_lanes 0.5       # switch lanes: a top-down drone shot of a sunny multi-lane bridge (lanes drawn over it)
full 18596130 3.0 5.2 f_imagine 0.38    # imagination removed: dandelion seeds lifting off into a peach sunset
full 8293012 1.5 3.3 f_eng 0.5          # engineers: an engineer in a hard hat measuring up a bright new room
full 9198577 0.0 2.2 f_stud 0.5         # students: a student writing notes over an open book
full 7581169 0.0 2.1 f_prof 0.3         # professionals: a man in a three-piece suit going over his notes, focused
full 10860983 15.0 3.8 f_daily 0.5      # every day: the sun breaking through pastel clouds
full 40898230 1.5 5.0 f_end 0.45        # train the brain before the panic: a woman, arms open, smiling in a garden
echo BROLL DONE
