#!/usr/bin/env bash
# v3: render the extra ocean shots, then the 3D world master, one after the other (4 CPUs).
cd "$(dirname "$0")/.." || exit 1
bash shots3d/render_v3.sh
bash world3d/render_master.sh
