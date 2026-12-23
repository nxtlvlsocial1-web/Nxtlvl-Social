# Nish Jewels photo collages (9 s, 1080x1920)

Two cut-out collage films in the layered style of a client reference: `panther.py` (She's Awake, Feline Muse Ring) and
`peacock.py` (Eyes on You, Blue Aura Hoops). The jewellery is the shop's own product photo, cut out, never redrawn.

    python panther.py OUTDIR 0 3.7 5.6 7.8     # film times in seconds, one PNG each
    python peacock.py OUTDIR 0 3.8 5.9 7.8

Needs `numpy` and `opencv-python`. `collage.py` holds the layers, camera depth, sparkle, mist and finish.

- Plants, birds, butterflies, the peacock eye: CC0 photos from iNaturalist, listed in `credits.json`.
- Clouds: Poly Haven `kloofendal_48d_partly_cloudy_puresky` (CC0). Moon: NASA SVS 4720 (public domain).
- Hills and palace: rendered in Blender with `tools/props.py`, ambientCG textures (CC0).
- `tools/` made the cut-outs once; its paths point to a temporary folder, so adjust them before running.
- Prices are from a saved copy of the shop list; check them on the site before posting.
