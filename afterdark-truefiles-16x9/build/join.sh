#!/bin/bash
# join.sh <story>: engine/core.js + blocks.js + kit.js + stories/<story>.js + run.js -> engine/assets/<story>.js (what the page loads)
set -e
cd "$(dirname "$0")/../engine"
cat core.js blocks.js kit.js "stories/$1.js" run.js > "assets/$1.js"
echo "assets/$1.js: $(wc -l < "assets/$1.js") lines"
