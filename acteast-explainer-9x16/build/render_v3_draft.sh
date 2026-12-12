#!/usr/bin/env bash
# v3 review draft: waits for the 3D world master, puts it in place, renders v3.html, mixes the sound. Run detached:
#   setsid nohup bash build/render_v3_draft.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
LOG=renders/v3_draft.log; : > $LOG
until grep -q "^EXIT" renders/world3d.log 2>/dev/null; do sleep 30; done
grep -q "^EXIT 0" renders/world3d.log || { echo "world master failed" >> $LOG; exit 1; }
cp renders/world3d_master.mp4 assets/video/world3d.mp4
python3 build/generate_v3.py >> $LOG 2>&1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
rm -f renders/master_v3.mp4
npx --yes hyperframes@0.8.203 render -c v3.html -w 3 --quality delivery -o renders/master_v3.mp4 >> $LOG 2>&1 < <(sleep infinity)
RC=$?; echo "RENDER EXIT $RC" >> $LOG
[ $RC -eq 0 ] && [ -s renders/master_v3.mp4 ] || exit 1
/root/tts/.venv/bin/python build/mix.py renders/master_v3.mp4 renders/acteast_explainer_reels_9x16_v3_draft.mp4 plan/sfx_events_v3.json >> $LOG 2>&1
echo "MIX EXIT $?" >> $LOG
