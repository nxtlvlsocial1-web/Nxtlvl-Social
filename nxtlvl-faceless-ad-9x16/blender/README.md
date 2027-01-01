# The 3D ad

One continuous take, 25 s at 30 fps, rendered with Blender 4.5 (Cycles).

1. `python look/fetch.py look/dl` downloads the CC0 camera, textures and lighting (Poly Haven).
2. `python ../build/screens.py screens` makes the phone screens (needs Pillow and numpy).
3. `blender -b --factory-startup -P ad.py -- <outdir> <first> <last> <percent> <samples> 1 gpu` renders frames 0-749. Finished frames are kept, so a stopped render carries on where it left off.

`FRAMES=3,90,300` renders only those frames. `logo.json` is the traced logo (`../build/logo_outline.py`).
