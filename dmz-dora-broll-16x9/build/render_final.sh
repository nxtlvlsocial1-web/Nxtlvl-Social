#!/bin/bash
# final render of dmz-dora-broll-16x9 (30 fps, delivery quality), fully detached; then the three frame-exact clips,
# a cover frame per clip and a full-length upload copy; writes DONE or FAILED
cd /home/user/Nxtlvl-Social/dmz-dora-broll-16x9 || exit 1
LOGD=/tmp/claude-0/s/773583489886/scratchpad/dmz-final
V=v1
N=nxtlvl_dmz-dora-broll_youtube_16x9
mkdir -p "$LOGD" renders
rm -rf renders/.hf-segments
rm -f renders/${N}_${V}*.mp4 renders/${N}_${V}*.png "$LOGD/render.status"
cut() { # name, first frame, frame count, cover frame (within the clip)
  ffmpeg -v error -y -i renders/${N}_${V}.mp4 -vf "trim=start_frame=$2:end_frame=$(($2 + $3)),setpts=PTS-STARTPTS" -an \
    -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r 30 -movflags +faststart renders/${N}_${V}_$1.mp4 \
  && ffmpeg -v error -y -i renders/${N}_${V}_$1.mp4 -vf "select=eq(n\,$4)" -frames:v 1 renders/${N}_${V}_$1_cover.png
}
if HYPERFRAMES_RENDER_DETACHED=1 HYPERFRAMES_NO_TELEMETRY=1 npx --yes hyperframes@0.10.46 render "$PWD" --quality delivery --workers 4 --fps 30 -o renders/${N}_${V}.mp4 < <(sleep infinity) > "$LOGD/render.log" 2>&1 \
  && cut shot1-fence-walk 0 180 150 >> "$LOGD/render.log" 2>&1 \
  && cut shot2-checkpoint 180 186 96 >> "$LOGD/render.log" 2>&1 \
  && cut shot3-observatory 366 210 150 >> "$LOGD/render.log" 2>&1; then
  echo DONE > "$LOGD/render.status"
else
  echo FAILED > "$LOGD/render.status"
fi
