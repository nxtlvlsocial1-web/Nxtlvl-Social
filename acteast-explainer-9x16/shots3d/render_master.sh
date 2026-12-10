#!/usr/bin/env bash
# Renders the 12 3D shots back to back (40.9 s) in delivery quality. Run detached:
#   setsid nohup bash shots3d/render_master.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")" || exit 1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
mkdir -p ../renders && rm -f ../renders/shots3d_master.mp4
npx --yes hyperframes@0.8.203 render -w 3 --quality delivery -o ../renders/shots3d_master.mp4 > ../renders/shots3d.log 2>&1 < <(sleep infinity)
echo "EXIT $?" >> ../renders/shots3d.log
