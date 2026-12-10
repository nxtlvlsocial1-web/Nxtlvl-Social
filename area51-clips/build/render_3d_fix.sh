#!/usr/bin/env bash
# Re-renders a few 3D shots without redoing the whole master. cache/shots3d_fix/ is a copy of shots3d/ whose
# shots.json lists only the shots to redo (same names and lengths as in plan/build.json); build/cut_shots.py then
# takes those shots from renders/shots3d_fix.mp4 instead of the master. Run detached:
#   setsid nohup bash build/render_3d_fix.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/../cache/shots3d_fix" || exit 1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
LOG=../../renders/shots3d_fix.log; : > $LOG
date >> $LOG
nice -n ${NICE:-5} npx --yes hyperframes@0.8.203 render -w ${WORKERS:-1} --quality delivery -o ../../renders/shots3d_fix.mp4 >> $LOG 2>&1 < <(sleep infinity)
echo "EXIT $?" >> $LOG
date >> $LOG
