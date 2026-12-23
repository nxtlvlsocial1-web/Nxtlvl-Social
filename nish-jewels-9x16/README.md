# Nish Jewels: 3D showcase posts

Post 1, Liquid Gold: the Sculpt Muse Ring on moonlit dunes. Brand rules: `brands/nish-jewels/brand.md`.

```
blender/sdf.py      builds a piece's mesh:           python sdf.py sculpt_muse .012   (a few minutes, once)
blender/fit.py      fits its shape to the photo:     python fit.py 75 refs/sculpt-muse-ring.jpg out
blender/match.py    renders it beside the photo:     python match.py sculpt_muse refs/sculpt-muse-ring.jpg 24.35 40.95 -.8 35.8 86.5 53.4 out
blender/dunes.py    renders a still of the scene:    python dunes.py out.png 1080 1920 72 hero|macro
```

Needs Python with bpy, numpy, scipy, scikit-image and Pillow. `blender/meshes/` is rebuilt, not committed.
