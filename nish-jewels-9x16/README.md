# Nish Jewels: 3D showcase posts

Post 1, Liquid Gold: the Sculpt Muse Ring on moonlit dunes. Brand rules: `brands/nish-jewels/brand.md`.

```
blender/muse.py, duo.py   the two rings as shapes: python muse.py mesh .012   (also: fit out.png seconds az,el ...)
blender/muse_trace.py     edges traced on the Sculpt Muse photo, checked against the ring's own symmetry
blender/match.py          a ring beside its photo:  python match.py sculpt_muse refs/sculpt-muse-ring.jpg blender/muse.json out
blender/dunes.py          the world, and stills:    python dunes.py out.png 1080 1920 72 hero|macro|duo|duo_macro
blender/film.py           the 9 seconds:            python film.py frames 1080 1920 64 0-269
overlays.py, assemble.sh  names, logo, final MP4:   ./assemble.sh frames 30 out.mp4
```

Shots: 0-4.2 s drop, splash, the Sculpt Muse forms out of the gold; 4.2-5.3 close-up; 5.3-7.6 Duo Dore wide and close; 7.6-9 logo,
back to the falling drop so it loops.

Needs Python with bpy, numpy, scipy, scikit-image and Pillow. `blender/meshes/` is rebuilt, not committed.
