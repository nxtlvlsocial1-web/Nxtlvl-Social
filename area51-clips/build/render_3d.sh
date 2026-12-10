#!/usr/bin/env bash
# Renders the 3D shots master (shots3d/: every insert shot back to back, 0.2 s of handle either side). Hours on a
# cloud machine, so run it detached:   setsid nohup bash build/render_3d.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/../shots3d" || exit 1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
mkdir -p ../renders
LOG=../renders/shots3d.log; : > $LOG
date >> $LOG
npx --yes hyperframes@0.8.203 render -w 3 --quality delivery -o ../renders/shots3d_master.mp4 >> $LOG 2>&1 < <(sleep infinity)
echo "EXIT $?" >> $LOG
date >> $LOG
