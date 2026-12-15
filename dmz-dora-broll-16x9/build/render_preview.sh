#!/bin/bash
# preview render of dmz-dora-broll-16x9 (30 fps, draft quality), fully detached; then an upload copy; writes DONE or FAILED
cd /home/user/Nxtlvl-Social/dmz-dora-broll-16x9 || exit 1
LOGD=/tmp/claude-0/s/773583489886/scratchpad/dmz-preview
mkdir -p "$LOGD" renders
rm -rf renders/.hf-segments
rm -f renders/nxtlvl_dmz-dora-broll_youtube_16x9_preview.mp4 renders/nxtlvl_dmz-dora-broll_youtube_16x9_preview_upload.mp4 "$LOGD/render.status"
if HYPERFRAMES_RENDER_DETACHED=1 HYPERFRAMES_NO_TELEMETRY=1 npx --yes hyperframes@0.10.46 render "$PWD" --quality draft --workers 4 --fps 30 -o renders/nxtlvl_dmz-dora-broll_youtube_16x9_preview.mp4 < <(sleep infinity) > "$LOGD/render.log" 2>&1 \
  && ffmpeg -v error -y -i renders/nxtlvl_dmz-dora-broll_youtube_16x9_preview.mp4 -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p -movflags +faststart -an renders/nxtlvl_dmz-dora-broll_youtube_16x9_preview_upload.mp4 >> "$LOGD/render.log" 2>&1; then
  echo DONE > "$LOGD/render.status"
else
  echo FAILED > "$LOGD/render.status"
fi
