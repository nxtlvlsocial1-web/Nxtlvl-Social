#!/bin/bash
# Renders the Blender shots (blender/*.py) and encodes them to assets/video/b_*.mp4. Run detached from the project dir:
#   setsid -f nohup bash build/render3d.sh > /dev/null 2>&1 < /dev/null      (log: cache/b3d/render3d.log)
# BLENDER=path, SHOTS="lanes sunrise clock heart", DEVICE=CPU|OPTIX|CUDA, SAMPLES, SCALE_FULL, SCALE_HOOK can be set.
cd "$(dirname "$0")/.."
B=${BLENDER:-blender}
SHOTS=${SHOTS:-"lanes sunrise clock heart"}
DEVICE=${DEVICE:-CPU}
mkdir -p cache/b3d assets/video
LOG=cache/b3d/render3d.log
echo "START $(date)" >> $LOG
for s in $SHOTS; do
  case $s in
    heart) OUT=b_hook; W=1080; H=860; SC=${SCALE_HOOK:-0.75}; SM=${SAMPLES:-16} ;;
    clock) OUT=b_time; W=1080; H=1920; SC=${SCALE_FULL:-0.6}; SM=${SAMPLES:-14} ;;
    lanes) OUT=b_lanes; W=1080; H=1920; SC=${SCALE_FULL:-0.6}; SM=${SAMPLES:-14} ;;
    sunrise) OUT=b_daily; W=1080; H=1920; SC=${SCALE_FULL:-0.6}; SM=${SAMPLES:-14} ;;
    *) echo "unknown shot $s" >> $LOG; exit 1 ;;
  esac
  D=cache/b3d/$s
  mkdir -p $D
  S0=$(date +%s)
  "$B" -b --factory-startup -P blender/$s.py -- --out $D --scale $SC --samples $SM --device $DEVICE >> cache/b3d/$s.log 2>&1
  RC=$?
  echo "$s BLENDER EXIT $RC $(( $(date +%s) - S0 )) s" >> $LOG
  if [ $RC -ne 0 ] || [ ! -s $D/f_0001.png ]; then echo "GEN FAILED $s" >> $LOG; exit 1; fi
  ffmpeg -v error -y -framerate 30 -i $D/f_%04d.png -vf "scale=$W:$H:flags=lanczos,unsharp=5:5:0.4,format=yuv420p" \
    -c:v libx264 -preset slow -crf 14 -movflags +faststart assets/video/$OUT.mp4 >> $LOG 2>&1
  echo "$s ENC EXIT $? -> assets/video/$OUT.mp4" >> $LOG
done
echo "ALL DONE $(date)" >> $LOG
