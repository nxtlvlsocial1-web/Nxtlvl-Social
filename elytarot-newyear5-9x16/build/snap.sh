#!/usr/bin/env bash
# Snapshots for review: build/snap.sh ny2 "0.3,5,9"   (regenerates index.html for that episode)
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1
python3 build/make.py "$1" > /dev/null && rm -rf "snapshots/$1" && npx --yes hyperframes@0.9.93 snapshot --at "$2" --no-end -o "snapshots/$1" --timeout 120000 > /dev/null 2>&1; echo "$1 $?"
