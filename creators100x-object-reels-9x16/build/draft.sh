#!/bin/bash
# draft.sh scale samples shots...
S=$(cd "$(dirname "$0")" && pwd); mkdir -p $S/out; PY=${PY:-python3}; sc=$1; sm=$2; shift 2
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c "$PY $S/shots.py --shot {} --scale $sc --samples $sm > $S/out/{}.log 2>&1; grep -E 'Error|line [0-9]+, in|READY' $S/out/{}.log | tail -4"
