#!/bin/bash
# render.sh <story> <cut> [shards]: renders every frame of out/<cut>/timeline.json (its "size" sets the frame) into
# out/<cut>/frames, fully detached: each shard is its own headless Chromium started with setsid nohup and a held-open input,
# so it outlives the shell that started it. <story> is the engine module (engine/stories/<story>.js); <cut> is e.g.
# dbcooper (the long-form) or dbcooper_reel.
cd "$(dirname "$0")/.."
S=$1; C=$2; N=${3:-3}
mkdir -p "out/$C/frames"
build/join.sh "$S" >/dev/null
for k in $(seq 0 $((N - 1))); do
  setsid nohup node build/frames.mjs frames "$S" "out/$C/timeline.json" "out/$C/frames" "$k" "$N" 24 > "out/$C/render_$k.log" 2>&1 < <(sleep infinity) &
done
echo "started $N shards for $C"
