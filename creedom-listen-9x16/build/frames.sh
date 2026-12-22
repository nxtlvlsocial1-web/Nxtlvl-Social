#!/usr/bin/env bash
# The reel Creedom checked (owner's file 7158CE89-...mov, 22.5 s, kept in assets/rec/reel.mov, gitignored) as pictures:
#   assets/img/fr00..fr22.jpg   one clear still per second (iris, film strip, cards)
#   assets/reel/p000..p224.jpg  10 fps playback for the phone and the call screen
cd "$(dirname "$0")/.." || exit 1; V=assets/rec/reel.mov; rm -rf assets/reel; mkdir -p assets/reel
AT=(0.3 1.5 2.5 3.1 4.5 5.7 6.6 7.4 8.9 9.85 11.0 11.5 12.5 13.35 14.25 16.15 16.9 17.7 18.95 20.1 20.6 21.4 22.0)   # moved off transitions; 15-18 are the flagged "Then ask" part
for i in "${!AT[@]}"; do ffmpeg -y -v error -ss "${AT[$i]}" -i $V -frames:v 1 -vf scale=540:960:flags=lanczos -q:v 3 "assets/img/fr$(printf %02d "$i").jpg" & (( i % 4 == 3 )) && wait; done
ffmpeg -v error -i $V -vf "fps=10,scale=432:768:flags=lanczos" -q:v 4 -start_number 0 assets/reel/p%03d.jpg; wait
