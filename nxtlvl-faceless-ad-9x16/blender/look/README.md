# Photoreal look test

Two Blender (Cycles) stills that test a photoreal version of the ad, plus the headline font sheet.

1. `python3 fetch.py dl` downloads the CC0 props, textures and lighting from Poly Haven.
2. Save `screen.html` as `screen.png` (720x1560); it is the picture on the phone.
3. `python look_test.py set|cup out/set.png 75 40 [threads]` (needs bpy 4.5).
4. `finish.sh` adds the film grade and builds the sheet. It needs the fonts in `ff/` (all OFL, from Fontsource) and `mont.ttf`.

Font options: 1 Boldonse, 2 Syne, 3 Big Shoulders, 4 Bodoni Moda Italic, 5 Gloock + Pinyon Script, 6 Michroma.
