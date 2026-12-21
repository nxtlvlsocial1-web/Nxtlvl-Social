#!/bin/bash
# upload.sh <file> <url-with-{n}> <part_size>: PUTs the file to Motion Reel in parts, retrying each part up to 4 times
F="$1"; URL="$2"; PS="$3"
d=$(mktemp -d -p /tmp/claude-0/s/735060431646/scratchpad) && split -b "$PS" -a 3 "$F" "$d/p" || exit 1
n=1
for f in "$d"/p*; do
  u="${URL//\{n\}/$n}"
  ok=0
  for try in 1 2 3 4; do
    if curl -sf --max-time 600 -X PUT --data-binary @"$f" "$u" > /dev/null; then ok=1; break; fi
    sleep $((try * 5))
  done
  [ $ok = 1 ] || { echo "part $n failed"; rm -r "$d"; exit 1; }
  echo "part $n ok"
  n=$((n+1))
done
rm -r "$d"; echo "all parts sent"
