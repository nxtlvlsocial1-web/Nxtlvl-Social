#!/usr/bin/env bash
# Preview render, then the sound mix. Run detached:
#   setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
mkdir -p renders && rm -f renders/master_draft.mp4
npx --yes hyperframes@0.8.203 render -w 3 -o renders/master_draft.mp4 > renders/draft.log 2>&1 < <(sleep infinity)
RC=$?
echo "EXIT $RC" >> renders/draft.log
if [ $RC -ne 0 ] || [ ! -s renders/master_draft.mp4 ]; then echo "MIX EXIT skipped (render failed)" >> renders/draft.log; exit 1; fi
/root/tts/.venv/bin/python build/captions.py >> renders/draft.log 2>&1
/root/tts/.venv/bin/python build/mix.py renders/master_draft.mp4 renders/acteast_talking-head_reels_9x16_v2_draft.mp4 >> renders/draft.log 2>&1
echo "MIX EXIT $?" >> renders/draft.log
