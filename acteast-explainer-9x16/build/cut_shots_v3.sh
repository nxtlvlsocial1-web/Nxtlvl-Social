#!/usr/bin/env bash
# Cuts the v3 extra shots master (shots3d/v3.html: jet, drill; 0.2 s handles) into assets/video/s3_jet.mp4, s3_drill.mp4.
cd "$(dirname "$0")/.." || exit 1
M=renders/shots3d_v3.mp4
t=0
for s in jet:2.6 drill:3.15; do
  n=${s%%:*}; d=${s##*:}
  a=$(python3 -c "print(round(($t + .2) * 30))"); b=$(python3 -c "print(round(($t + $d + .4) * 30))")
  ffmpeg -v error -y -i $M -vf "trim=start_frame=$a:end_frame=$b,setpts=PTS-STARTPTS" -an -r 30 -c:v libx264 -preset slow -crf 10 -pix_fmt yuv420p \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart assets/video/s3_$n.mp4 || exit 1
  echo "s3_$n.mp4 frames $a-$b"
  t=$(python3 -c "print(round($t + $d + .4, 2))")
done
