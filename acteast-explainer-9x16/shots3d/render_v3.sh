#!/usr/bin/env bash
# Renders the v3 extra 3D shots (jet, joint drill; 6.55 s) in delivery quality. Run detached:
#   setsid nohup bash shots3d/render_v3.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")" || exit 1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
mkdir -p ../renders && rm -f ../renders/shots3d_v3.mp4
npx --yes hyperframes@0.8.203 render -c v3.html -w 2 --quality delivery -o ../renders/shots3d_v3.mp4 > ../renders/shots3d_v3.log 2>&1 < <(sleep infinity)
echo "EXIT $?" >> ../renders/shots3d_v3.log
