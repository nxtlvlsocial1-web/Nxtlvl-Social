#!/usr/bin/env bash
# The final in delivery quality (the owner asked for it directly, no preview), then the sound mix. Run detached:
#   setsid nohup bash build/render_final.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
mkdir -p renders && rm -f renders/master_final.mp4 renders/acteast_explainer_reels_9x16_v1_final.mp4
npx --yes hyperframes@0.8.203 render -w 3 --quality delivery -o renders/master_final.mp4 > renders/final.log 2>&1 < <(sleep infinity)
RC=$?
echo "EXIT $RC" >> renders/final.log
if [ $RC -ne 0 ] || [ ! -s renders/master_final.mp4 ]; then echo "MIX EXIT skipped (render failed)" >> renders/final.log; exit 1; fi
/root/tts/.venv/bin/python build/mix.py renders/master_final.mp4 renders/acteast_explainer_reels_9x16_v1_final.mp4 >> renders/final.log 2>&1
echo "MIX EXIT $?" >> renders/final.log
