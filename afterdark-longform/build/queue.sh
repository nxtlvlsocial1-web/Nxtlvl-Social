#!/bin/bash
# queue.sh: builds every episode in turn as soon as its narration exists; logs to out/queue.log
cd /home/user/Nxtlvl-Social/afterdark-longform || exit 1
for k in file02 file03 file04 file05 file06 file07; do
  until [ -f out/$k/timeline.json ]; do sleep 30; done
  if [ -f out/$k/afterdark_${k}_youtube_16x9.mp4 ] && [ -f out/$k/BUILT ]; then continue; fi
  echo "$(date -u +%T) start $k" >> out/queue.log
  if python3 build/assemble.py $k >> out/queue.log 2>&1; then touch out/$k/BUILT; echo "$(date -u +%T) built $k" >> out/queue.log; else echo "$(date -u +%T) FAILED $k" >> out/queue.log; fi
done
echo "$(date -u +%T) queue done" >> out/queue.log
