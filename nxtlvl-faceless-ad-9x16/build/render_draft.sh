#!/bin/bash
# detached draft render: bash build/render_draft.sh
cd "$(dirname "$0")/.."; export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
setsid nohup npx --yes hyperframes@0.8.203 render --quality standard --fps 30 --workers 3 --output renders/draft.mp4 > renders/draft.log 2>&1 < <(sleep infinity) &
