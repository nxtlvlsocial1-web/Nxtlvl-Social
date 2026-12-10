#!/usr/bin/env bash
# Renders the seven shorts in delivery quality and mixes their sound. Needs the 3D insert clips (build/cut_shots.py)
# and the trimmed source clips (build/cut_src.py) in assets/video. Run detached:
#   setsid nohup bash build/render_all.sh > /dev/null 2>&1 < /dev/null &        (CLIPS="c3 c5" to redo some)
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RENDER_DETACHED=1
LOG=renders/all.log; date > $LOG
declare -A NAME=( [c1]=01-kya-hai [c2]=02-pahunch-gaya [c3]=03-gps-network-band [c4]=04-gate-band-ho-gaya [c5]=05-alien-shop [c6]=06-aliens-sun-rahe-hain [c7]=07-log-mazaak-udaate-the )
for c in ${CLIPS:-c1 c2 c3 c4 c5 c6 c7}; do
  rm -f renders/${c}_picture.mp4
  npx --yes hyperframes@0.8.203 render -c $c.html -w 3 --quality delivery -o renders/${c}_picture.mp4 > renders/$c.log 2>&1 < <(sleep infinity)
  echo "$c PICTURE EXIT $? $(date +%T)" >> $LOG
  /root/tts/.venv/bin/python build/mix.py $c renders/${c}_picture.mp4 renders/area51_${NAME[$c]}_shorts_9x16_v1.mp4 >> $LOG 2>&1
  echo "$c MIX EXIT $? $(date +%T)" >> $LOG
done
echo "ALL DONE $(date +%T)" >> $LOG
