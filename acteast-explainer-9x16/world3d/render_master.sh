#!/usr/bin/env bash
# Renders the v3 3D world master (174.1 s: map, summit hall, arrival) in delivery quality. Run detached:
#   setsid nohup bash world3d/render_master.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")" || exit 1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
mkdir -p ../renders && rm -f ../renders/world3d_master.mp4
npx --yes hyperframes@0.8.203 render -w 3 --quality delivery -o ../renders/world3d_master.mp4 > ../renders/world3d.log 2>&1 < <(sleep infinity)
echo "EXIT $?" >> ../renders/world3d.log
