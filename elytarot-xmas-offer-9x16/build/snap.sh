#!/usr/bin/env bash
# Snapshots for review: build/snap.sh "0.5,5,9" [outdir]   (regenerates index.html)
cd "$(dirname "$0")/.." || exit 1
export HYPERFRAMES_NO_TELEMETRY=1
O=${2:-snapshots/offer}
python3 build/make.py > /dev/null && rm -rf "$O" && npx --yes hyperframes@0.9.93 snapshot --at "$1" --no-end -o "$O" --timeout 120000 > /dev/null 2>&1; echo "snap $?"
