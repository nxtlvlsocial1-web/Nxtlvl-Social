#!/bin/bash
# final render of zurel-quadcopter-9x16 (30 fps, high quality), fully detached; then a two-pass upload copy under 100 MB; writes DONE or FAILED
cd /home/user/Nxtlvl-Social/zurel-quadcopter-9x16 || exit 1
LOGD=/tmp/claude-0/s/561563916566/scratchpad/zurel-final
mkdir -p "$LOGD" renders
rm -rf /home/user/Nxtlvl-Social/zurel-quadcopter-9x16/renders/.hf-segments
rm -f renders/zurel_quadcopter-how-it-works_reels_9x16_v2_final.mp4 renders/zurel_quadcopter-how-it-works_reels_9x16_v2_final_upload.mp4 "$LOGD/render.status"
if HYPERFRAMES_RENDER_DETACHED=1 HYPERFRAMES_NO_TELEMETRY=1 npx --yes hyperframes@0.8.203 render "$PWD" --quality high --workers 4 --fps 30 -o renders/zurel_quadcopter-how-it-works_reels_9x16_v2_final.mp4 < <(sleep infinity) > "$LOGD/render.log" 2>&1 \
  && (cd "$LOGD" && ffmpeg -v error -y -i "$OLDPWD/renders/zurel_quadcopter-how-it-works_reels_9x16_v2_final.mp4" -c:v libx264 -preset slow -b:v 13M -maxrate 18M -bufsize 26M -pix_fmt yuv420p -pass 1 -an -f mp4 /dev/null \
  && ffmpeg -v error -y -i "$OLDPWD/renders/zurel_quadcopter-how-it-works_reels_9x16_v2_final.mp4" -c:v libx264 -preset slow -b:v 13M -maxrate 18M -bufsize 26M -pix_fmt yuv420p -pass 2 -movflags +faststart -c:a aac -b:a 256k "$OLDPWD/renders/zurel_quadcopter-how-it-works_reels_9x16_v2_final_upload.mp4") >> "$LOGD/render.log" 2>&1; then
  echo DONE > "$LOGD/render.status"
else
  echo FAILED > "$LOGD/render.status"
fi
