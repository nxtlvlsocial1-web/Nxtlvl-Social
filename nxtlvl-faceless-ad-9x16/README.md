# AI.NXTLVL faceless Meta ad (25 s, 9:16)

Draft 2: photoreal 3D, no real faces, no voiceover yet, subtitles burned in.

- `blender/`: the 3D film (see its README). `render_laptop.ps1` renders it, `finish_laptop.ps1` redoes the end card, encodes and uploads.
- `build/grade.txt`: colour grade. The glow on top is blended in RGB (`gbrp`), otherwise it tints everything pink.
- `assets/video/film.mp4` (not in git): the graded film under the text.
- `index.html`: headlines (`HEADS`, Syne ExtraBold), subtitles (`SUBS`, Montserrat), flashes, viewfinder corners.
- `build/mix.py <project>`: makes `assets/audio/mix.wav` (own music bed plus sound effects, see `assets/sfx/CREDITS.md`).
- `build/render_draft.sh`: detached draft render.

Colours come from the Nxtlvl design and skills book: Violet Fold (background) and Neon Dusk (the phone).
