#!/bin/bash
# render.sh <story> [shards]: renders every frame of out/<story>/timeline.json into out/<story>/frames, fully detached.
# Each shard is its own headless Chromium; run it with setsid nohup so it outlives the shell that started it.
cd "$(dirname "$0")/.."
S=$1; N=${2:-2}
mkdir -p "out/$S/frames"
build/join.sh "$S" >/dev/null
for k in $(seq 0 $((N - 1))); do
  setsid nohup node build/frames.mjs frames "$S" "out/$S/timeline.json" "out/$S/frames" "$k" "$N" 24 > "out/$S/render_$k.log" 2>&1 < <(sleep infinity) &
done
echo "started $N shards for $S"
