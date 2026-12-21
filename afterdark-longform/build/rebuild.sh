#!/bin/bash
cd /home/user/Nxtlvl-Social/afterdark-longform || exit 1
for k in "$@"; do
  rm -f out/$k/BUILT
  echo "$(date -u +%T) rebuild $k" >> out/queue.log
  if python3 build/assemble.py $k > out/$k/rebuild.log 2>&1; then touch out/$k/BUILT; echo "$(date -u +%T) rebuilt $k" >> out/queue.log; else echo "$(date -u +%T) FAILED rebuild $k" >> out/queue.log; fi
done
