#!/bin/bash
cd /home/user/Nxtlvl-Social/machbizz-review-9x16
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
npx --yes hyperframes@0.8.203 render -w 4 --quality draft -o renders/video_draft.mp4 > renders/draft.log 2>&1
echo "RENDER EXIT $?" >> renders/draft.log
