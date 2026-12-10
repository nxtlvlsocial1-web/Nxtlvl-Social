#!/usr/bin/env bash
# Cuts the 3D shots master (shots3d/, 12 shots back to back, each with 0.2 s of handle either side) into the clip files
# the film uses: assets/video/s3_<name>.mp4. Frame-exact, near-lossless re-encode.
cd "$(dirname "$0")/.." || exit 1
M=renders/shots3d_master.mp4
t=0
for s in storm:2.6 street1:2.4 village:2.1 shore:2.1 palms:3.9 flood:4.2 street2:3.4 river:3.8 cargo:2.8 port1:2.9 port2:2.9 cargo2:3.0; do
  n=${s%%:*}; d=${s##*:}
  a=$(python3 -c "print(round(($t + .2) * 30))"); b=$(python3 -c "print(round(($t + $d + .4) * 30))")
  ffmpeg -v error -y -i $M -vf "trim=start_frame=$a:end_frame=$b,setpts=PTS-STARTPTS" -an -r 30 -c:v libx264 -preset slow -crf 10 -pix_fmt yuv420p \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart assets/video/s3_$n.mp4 || exit 1
  echo "s3_$n.mp4 frames $a-$b ($(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 assets/video/s3_$n.mp4))"
  t=$(python3 -c "print(round($t + $d + .4, 2))")
done
